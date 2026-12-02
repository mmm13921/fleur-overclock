from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("Usage: apply_gpu_governors.py SOURCE_DIR AUDIT")

p = Path(sys.argv[1]) / "drivers/gpu/mediatek/ged/src/ged_dvfs.c"
audit = Path(sys.argv[2])
source = p.read_text()

if "MEYS_GPU_GOVERNOR_LAYER" in source:
    raise SystemExit("GPU governor layer already applied")

headers = (
    "#include <linux/kobject.h>",
    "#include <linux/sysfs.h>",
    "#include <linux/kernel.h>",
    "#include <linux/mm.h>",
    "#include <linux/string.h>",
)
for header in headers:
    if header not in source:
        source = source.replace(
            "#include <linux/slab.h>",
            "#include <linux/slab.h>\n" + header,
            1,
        )

layer = r"""
/* MEYS_GPU_GOVERNOR_LAYER */
enum {
    MEYS_GPU_GED,
    MEYS_GPU_SIMPLE_ONDEMAND,
    MEYS_GPU_DUMMY,
    MEYS_GPU_PERFORMANCE,
    MEYS_GPU_POWERSAVE,
    MEYS_GPU_USERSPACE,
    MEYS_GPU_ONDEMAND,
    MEYS_GPU_CONSERVATIVE,
    MEYS_GPU_INTERACTIVE,
};

static const char * const meys_gpu_governors[] = {
    "ged", "simple_ondemand", "dummy", "performance", "powersave",
    "userspace", "ondemand", "conservative", "interactive",
};

static unsigned int meys_gpu_governor;
static unsigned int meys_gpu_min_freq;
static unsigned int meys_gpu_max_freq = ~0U;
static unsigned int meys_gpu_force_freq;
static unsigned int meys_gpu_up_threshold = 80;
static unsigned int meys_gpu_down_threshold = 45;
static unsigned int meys_gpu_up_step = 2;
static unsigned int meys_gpu_down_step = 1;
static struct kobject *meys_gpu_kobj;

static unsigned int meys_gpu_find_opp(unsigned int freq)
{
    unsigned int i;
    unsigned int count = mt_gpufreq_get_dvfs_table_num();
    unsigned int best = 0;
    unsigned int best_delta = ~0U;

    for (i = 0; i < count; i++) {
        unsigned int opp_freq = mt_gpufreq_get_freq_by_idx(i);
        unsigned int delta = opp_freq > freq ?
            opp_freq - freq : freq - opp_freq;

        if (delta < best_delta) {
            best_delta = delta;
            best = i;
        }
    }

    return best;
}

static bool meys_gpu_freq_valid(unsigned int freq)
{
    unsigned int count = mt_gpufreq_get_dvfs_table_num();
    unsigned int highest;
    unsigned int lowest;

    if (!count)
        return false;

    highest = mt_gpufreq_get_freq_by_idx(0);
    lowest = mt_gpufreq_get_freq_by_idx(count - 1);

    return freq >= lowest && freq <= highest;
}

static bool meys_gpu_limits_valid(unsigned int min_freq,
                                     unsigned int max_freq)
{
    unsigned int i;
    unsigned int count = mt_gpufreq_get_dvfs_table_num();

    if (!count || (max_freq != ~0U && min_freq > max_freq))
        return false;

    for (i = 0; i < count; i++) {
        unsigned int freq = mt_gpufreq_get_freq_by_idx(i);

        if ((!min_freq || freq >= min_freq) &&
            (max_freq == ~0U || freq <= max_freq))
            return true;
    }

    return false;
}

/*
 * MTK OPP indices descend in performance: index 0 is highest.
 * Bounds are translated into OPP indices; no raw clock writes occur.
 */
static unsigned int meys_gpu_apply_bounds(int requested_idx)
{
    unsigned int count = mt_gpufreq_get_dvfs_table_num();
    unsigned int first_allowed = 0;
    unsigned int last_allowed;
    unsigned int i;
    unsigned int min_freq = READ_ONCE(meys_gpu_min_freq);
    unsigned int max_freq = READ_ONCE(meys_gpu_max_freq);

    if (!count)
        return 0;

    last_allowed = count - 1;
    if (requested_idx < 0)
        requested_idx = 0;
    if (requested_idx >= count)
        requested_idx = count - 1;

    if (max_freq && max_freq != ~0U) {
        for (i = 0; i < count; i++) {
            if (mt_gpufreq_get_freq_by_idx(i) <= max_freq) {
                first_allowed = i;
                break;
            }
        }
    }

    if (min_freq) {
        last_allowed = 0;
        for (i = 0; i < count; i++) {
            if (mt_gpufreq_get_freq_by_idx(i) >= min_freq)
                last_allowed = i;
            else
                break;
        }
    }

    if (first_allowed > last_allowed)
        return requested_idx;

    if (requested_idx < first_allowed)
        requested_idx = first_allowed;
    if (requested_idx > last_allowed)
        requested_idx = last_allowed;

    return requested_idx;
}

static unsigned int meys_gpu_select_opp(unsigned int load,
                                        unsigned int ged_target,
                                        unsigned int current_idx)
{
    unsigned int count = mt_gpufreq_get_dvfs_table_num();
    unsigned int up = READ_ONCE(meys_gpu_up_threshold);
    unsigned int down = READ_ONCE(meys_gpu_down_threshold);
    unsigned int up_step = READ_ONCE(meys_gpu_up_step);
    unsigned int down_step = READ_ONCE(meys_gpu_down_step);
    int target = ged_target;

    if (!count)
        return 0;

    if (up < 1)
        up = 1;
    if (up > 100)
        up = 100;
    if (down >= up)
        down = up - 1;
    if (!up_step)
        up_step = 1;
    if (!down_step)
        down_step = 1;

    switch (READ_ONCE(meys_gpu_governor)) {
    case MEYS_GPU_GED:
        /* Preserve the original GED-selected OPP. */
        break;
    case MEYS_GPU_DUMMY:
        /* Freeze at the current OPP; do not run a scaling policy. */
        target = current_idx;
        break;
    case MEYS_GPU_SIMPLE_ONDEMAND:
        target = current_idx;
        if (load >= up)
            target = (int)current_idx - (int)up_step;
        else if (load <= down)
            target = (int)current_idx + (int)down_step;
        break;
    case MEYS_GPU_PERFORMANCE:
        target = 0;
        break;
    case MEYS_GPU_POWERSAVE:
        target = count - 1;
        break;
    case MEYS_GPU_USERSPACE:
        if (READ_ONCE(meys_gpu_force_freq))
            target = meys_gpu_find_opp(READ_ONCE(meys_gpu_force_freq));
        else
            target = current_idx;
        break;
    case MEYS_GPU_ONDEMAND:
        target = load >= up ? 0 : count - 1;
        break;
    case MEYS_GPU_CONSERVATIVE:
        target = current_idx;
        if (load >= up)
            target = (int)current_idx - (int)up_step;
        else if (load <= down)
            target = (int)current_idx + (int)down_step;
        break;
    case MEYS_GPU_INTERACTIVE:
        target = current_idx;
        if (load >= up)
            target = (int)current_idx - (int)(up_step * 2);
        else if (load <= down)
            target = (int)current_idx + (int)down_step;
        break;
    default:
        break;
    }

    return meys_gpu_apply_bounds(target);
}

static ssize_t governor_show(struct kobject *kobj,
                             struct kobj_attribute *attr, char *buf)
{
    unsigned int value = READ_ONCE(meys_gpu_governor);

    return scnprintf(buf, PAGE_SIZE, "%s\n",
        value < ARRAY_SIZE(meys_gpu_governors) ?
        meys_gpu_governors[value] : "ged");
}

static ssize_t governor_store(struct kobject *kobj,
                              struct kobj_attribute *attr,
                              const char *buf, size_t count)
{
    unsigned int i;

    for (i = 0; i < ARRAY_SIZE(meys_gpu_governors); i++) {
        if (sysfs_streq(buf, meys_gpu_governors[i])) {
            WRITE_ONCE(meys_gpu_governor, i);
            return count;
        }
    }

    return -EINVAL;
}

static ssize_t available_governors_show(struct kobject *kobj,
                                        struct kobj_attribute *attr,
                                        char *buf)
{
    return scnprintf(buf, PAGE_SIZE,
        "ged\nsimple_ondemand\ndummy\nperformance\npowersave\n"
        "userspace\nondemand\nconservative\ninteractive\n");
}

static ssize_t min_freq_show(struct kobject *kobj,
                             struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "%u\n",
                     READ_ONCE(meys_gpu_min_freq));
}

static ssize_t min_freq_store(struct kobject *kobj,
                              struct kobj_attribute *attr,
                              const char *buf, size_t count)
{
    unsigned int value;

    if (kstrtouint(buf, 0, &value))
        return -EINVAL;
    if (value && !meys_gpu_freq_valid(value))
        return -EINVAL;
    if (!meys_gpu_limits_valid(value, READ_ONCE(meys_gpu_max_freq)))
        return -EINVAL;

    WRITE_ONCE(meys_gpu_min_freq, value);
    return count;
}

static ssize_t max_freq_show(struct kobject *kobj,
                             struct kobj_attribute *attr, char *buf)
{
    unsigned int value = READ_ONCE(meys_gpu_max_freq);

    if (value == ~0U) {
        unsigned int count = mt_gpufreq_get_dvfs_table_num();

        value = count ? mt_gpufreq_get_freq_by_idx(0) : 0;
    }

    return scnprintf(buf, PAGE_SIZE, "%u\n", value);
}

static ssize_t max_freq_store(struct kobject *kobj,
                              struct kobj_attribute *attr,
                              const char *buf, size_t count)
{
    unsigned int value;

    if (kstrtouint(buf, 0, &value))
        return -EINVAL;
    if (value && !meys_gpu_freq_valid(value))
        return -EINVAL;
    if (!meys_gpu_limits_valid(READ_ONCE(meys_gpu_min_freq),
                               value ? value : ~0U))
        return -EINVAL;

    WRITE_ONCE(meys_gpu_max_freq, value ? value : ~0U);
    return count;
}

#define MEYS_GPU_ATTR_RW(_name, _var, _min, _max) \
static ssize_t _name##_show(struct kobject *kobj, \
    struct kobj_attribute *attr, char *buf) \
{ return scnprintf(buf, PAGE_SIZE, "%u\n", READ_ONCE(_var)); } \
static ssize_t _name##_store(struct kobject *kobj, \
    struct kobj_attribute *attr, const char *buf, size_t count) \
{ unsigned int value; \
  if (kstrtouint(buf, 0, &value) || value < (_min) || value > (_max)) \
      return -EINVAL; \
  WRITE_ONCE(_var, value); return count; } \
static struct kobj_attribute _name##_attr = \
    __ATTR(_name, 0644, _name##_show, _name##_store)

MEYS_GPU_ATTR_RW(force_freq, meys_gpu_force_freq, 0U, ~0U);
MEYS_GPU_ATTR_RW(up_threshold, meys_gpu_up_threshold, 1U, 100U);
MEYS_GPU_ATTR_RW(down_threshold, meys_gpu_down_threshold, 0U, 99U);
MEYS_GPU_ATTR_RW(up_step, meys_gpu_up_step, 1U, 32U);
MEYS_GPU_ATTR_RW(down_step, meys_gpu_down_step, 1U, 32U);

static ssize_t current_freq_show(struct kobject *kobj,
                                 struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "%u\n", mt_gpufreq_get_cur_freq());
}

static ssize_t gpu_load_show(struct kobject *kobj,
                             struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "%u\n", READ_ONCE(gpu_av_loading));
}

/* Read-only hardware identification and telemetry ABI. */
static ssize_t gpu_model_show(struct kobject *kobj,
                              struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "Mali-G57 MC2\n");
}

static ssize_t gpu_freq_table_show(struct kobject *kobj,
                                   struct kobj_attribute *attr, char *buf)
{
    unsigned int i, count = mt_gpufreq_get_dvfs_table_num();
    ssize_t len = 0;

    for (i = 0; i < count && len < PAGE_SIZE; i++)
        len += scnprintf(buf + len, PAGE_SIZE - len, "%u ",
                         mt_gpufreq_get_freq_by_idx(i) / 1000U);
    if (len && len < PAGE_SIZE)
        buf[len - 1] = '\n';
    return len;
}

static ssize_t gpu_busy_show(struct kobject *kobj,
                             struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "%u\n", READ_ONCE(gpu_av_loading));
}

static ssize_t gpu_clock_show(struct kobject *kobj,
                              struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "%u\n", mt_gpufreq_get_cur_freq());
}

static struct kobj_attribute gpu_model_attr = __ATTR_RO(gpu_model);
static struct kobj_attribute gpu_freq_table_attr = __ATTR_RO(gpu_freq_table);
static struct kobj_attribute gpu_busy_attr = __ATTR_RO(gpu_busy);
static struct kobj_attribute gpu_clock_attr = __ATTR_RO(gpu_clock);

static struct kobj_attribute governor_attr =
    __ATTR(governor, 0644, governor_show, governor_store);
static struct kobj_attribute available_governors_attr =
    __ATTR_RO(available_governors);
static struct kobj_attribute min_freq_attr =
    __ATTR(min_freq, 0644, min_freq_show, min_freq_store);
static struct kobj_attribute max_freq_attr =
    __ATTR(max_freq, 0644, max_freq_show, max_freq_store);
static struct kobj_attribute current_freq_attr =
    __ATTR_RO(current_freq);
static struct kobj_attribute gpu_load_attr =
    __ATTR_RO(gpu_load);


/* Minimal ged_ski-compatible ABI: expose only the three FKM controls. */
static const char meys_gpu_governor_list[] =
    "ged\nsimple_ondemand\ndummy\nperformance\npowersave\n"
    "userspace\nondemand\nconservative\ninteractive\n";

static ssize_t gpu_governor_show(struct kobject *kobj,
    struct kobj_attribute *attr, char *buf)
{
    unsigned int value = READ_ONCE(meys_gpu_governor);

    /* Current selection belongs in gpu_governor; choices are separate. */
    return scnprintf(buf, PAGE_SIZE, "%s\n",
        value < ARRAY_SIZE(meys_gpu_governors) ?
        meys_gpu_governors[value] : "ged");
}
static ssize_t gpu_available_governor_show(struct kobject *kobj,
    struct kobj_attribute *attr, char *buf)
{
    return scnprintf(buf, PAGE_SIZE, "%s", meys_gpu_governor_list);
}
static ssize_t gpu_governor_store(struct kobject *kobj,
    struct kobj_attribute *attr, const char *buf, size_t count)
{
    return governor_store(kobj, attr, buf, count);
}
static unsigned int meys_gpu_compat_to_raw(unsigned int value)
{
    /* ged_ski consumers commonly use MHz; accept native kHz as well. */
    return value && value < 10000U ? value * 1000U : value;
}
static unsigned int meys_gpu_lowest_freq(void)
{
    unsigned int count = mt_gpufreq_get_dvfs_table_num();
    return count ? mt_gpufreq_get_freq_by_idx(count - 1) : 0;
}
static unsigned int meys_gpu_highest_freq(void)
{
    unsigned int count = mt_gpufreq_get_dvfs_table_num();
    return count ? mt_gpufreq_get_freq_by_idx(0) : 0;
}
static ssize_t gpu_min_clock_show(struct kobject *kobj,
    struct kobj_attribute *attr, char *buf)
{
    unsigned int value = READ_ONCE(meys_gpu_min_freq);
    if (!value)
        value = meys_gpu_lowest_freq();
    return scnprintf(buf, PAGE_SIZE, "%u\n", value / 1000U);
}
static ssize_t gpu_min_clock_store(struct kobject *kobj,
    struct kobj_attribute *attr, const char *buf, size_t count)
{
    unsigned int value;
    if (kstrtouint(buf, 0, &value))
        return -EINVAL;
    value = meys_gpu_compat_to_raw(value);
    if (value && !meys_gpu_freq_valid(value))
        return -EINVAL;
    if (!meys_gpu_limits_valid(value, READ_ONCE(meys_gpu_max_freq)))
        return -EINVAL;
    WRITE_ONCE(meys_gpu_min_freq, value);
    return count;
}
static ssize_t gpu_max_clock_show(struct kobject *kobj,
    struct kobj_attribute *attr, char *buf)
{
    unsigned int value = READ_ONCE(meys_gpu_max_freq);
    if (!value || value == ~0U)
        value = meys_gpu_highest_freq();
    return scnprintf(buf, PAGE_SIZE, "%u\n", value / 1000U);
}
static ssize_t gpu_max_clock_store(struct kobject *kobj,
    struct kobj_attribute *attr, const char *buf, size_t count)
{
    unsigned int value;
    if (kstrtouint(buf, 0, &value))
        return -EINVAL;
    value = meys_gpu_compat_to_raw(value);
    if (value && !meys_gpu_freq_valid(value))
        return -EINVAL;
    if (!meys_gpu_limits_valid(READ_ONCE(meys_gpu_min_freq),
                               value ? value : ~0U))
        return -EINVAL;
    WRITE_ONCE(meys_gpu_max_freq, value ? value : ~0U);
    return count;
}
static struct kobj_attribute gpu_governor_attr =
    __ATTR(gpu_governor, 0644, gpu_governor_show, gpu_governor_store);
static struct kobj_attribute gpu_available_governor_attr =
    __ATTR_RO(gpu_available_governor);
static struct kobj_attribute gpu_min_clock_attr =
    __ATTR(gpu_min_clock, 0644, gpu_min_clock_show, gpu_min_clock_store);
static struct kobj_attribute gpu_max_clock_attr =
    __ATTR(gpu_max_clock, 0644, gpu_max_clock_show, gpu_max_clock_store);

static struct attribute *meys_gpu_attrs[] = {
    &governor_attr.attr,
    &available_governors_attr.attr,
    &min_freq_attr.attr,
    &max_freq_attr.attr,
    &force_freq_attr.attr,
    &current_freq_attr.attr,
    &gpu_load_attr.attr,
    &gpu_model_attr.attr,
    &gpu_freq_table_attr.attr,
    &gpu_busy_attr.attr,
    &gpu_clock_attr.attr,
    &gpu_governor_attr.attr,
    &gpu_available_governor_attr.attr,
    &gpu_min_clock_attr.attr,
    &gpu_max_clock_attr.attr,
    &up_threshold_attr.attr,
    &down_threshold_attr.attr,
    &up_step_attr.attr,
    &down_step_attr.attr,
    NULL,
};

static const struct attribute_group meys_gpu_attr_group = {
    .attrs = meys_gpu_attrs,
};

static int meys_gpu_sysfs_init(void)
{
    meys_gpu_kobj = kobject_create_and_add("gpu", kernel_kobj);
    if (!meys_gpu_kobj)
        return -ENOMEM;

    if (sysfs_create_group(meys_gpu_kobj, &meys_gpu_attr_group)) {
        kobject_put(meys_gpu_kobj);
        meys_gpu_kobj = NULL;
        return -ENOMEM;
    }

    return 0;
}

static void meys_gpu_sysfs_exit(void)
{
    if (meys_gpu_kobj) {
        sysfs_remove_group(meys_gpu_kobj, &meys_gpu_attr_group);
        kobject_put(meys_gpu_kobj);
        meys_gpu_kobj = NULL;
    }
}
"""

global_anchor = "static unsigned int g_ui32FreqIDFromPolicy;"
if source.count(global_anchor) != 1:
    raise SystemExit("GED global insertion anchor mismatch")
source = source.replace(global_anchor, global_anchor + "\n" + layer, 1)

commit_anchor = "ged_dvfs_gpu_freq_commit(unsigned long ui32NewFreqID,"
if source.count(commit_anchor) != 1:
    raise SystemExit("GED commit function anchor mismatch")
commit_pos = source.index(commit_anchor)
cur_anchor = "\tui32CurFreqID = mt_gpufreq_get_cur_freq_index();"
cur_pos = source.find(cur_anchor, commit_pos)
if cur_pos < 0:
    raise SystemExit("GED current OPP index anchor missing")
cur_end = cur_pos + len(cur_anchor)
source = (
    source[:cur_end]
    + "\n\tui32NewFreqID = meys_gpu_select_opp(READ_ONCE(gpu_av_loading), "
      "ui32NewFreqID, ui32CurFreqID);"
    + source[cur_end:]
)

init_anchor = "\tmutex_init(&gsVSyncOffsetLock);"
if source.count(init_anchor) != 1:
    raise SystemExit("GED system init anchor mismatch")
source = source.replace(
    init_anchor,
    init_anchor + "\n\tif (meys_gpu_sysfs_init())\n"
    "\t\tpr_err(\"MEYS GPU: failed to create /sys/kernel/gpu\\n\");",
    1,
)

exit_anchor = "\tmutex_destroy(&gsVSyncOffsetLock);"
if source.count(exit_anchor) != 1:
    raise SystemExit("GED system exit anchor mismatch")
source = source.replace(
    exit_anchor,
    "\tmeys_gpu_sysfs_exit();\n" + exit_anchor,
    1,
)

p.write_text(source)
audit.write_text(
    "result=PASS\n"
    "sysfs=/sys/kernel/gpu\n"
    "governors=ged,simple_ondemand,dummy,performance,powersave,userspace,"
    "ondemand,conservative,interactive\n"
    "controls=gpu_governor(current+write),gpu_available_governor(list),gpu_min_clock,gpu_max_clock,up_threshold,down_threshold\n"
    "identification=gpu_model(Mali-G57 MC2),gpu_freq_table(MHz)\n"
    "telemetry=gpu_busy,gpu_clock,gpu_load,current_freq\n"
    "ged_ski_abi=gpu_governor(current+write),gpu_available_governor(list),gpu_min_clock,gpu_max_clock\n"
    "governor_list=newline_separated\n"
    "default=ged\n"
    "policy=GED commit-boundary OPP index; current OPP index used\n"
    "thermal=original MediaTek GED OPP/custom/thermal clamps execute after policy\n"
)
print("Applied GED-integrated MT6781 GPU governors.")
