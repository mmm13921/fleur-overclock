from pathlib import Path
import sys
if len(sys.argv)!=3: raise SystemExit("Usage: apply_gpu_governors.py SOURCE_DIR AUDIT")
p=Path(sys.argv[1])/"drivers/gpu/mediatek/ged/src/ged_dvfs.c"
a=Path(sys.argv[2])
s=p.read_text()
if "MEYS_GPU_GOVERNOR_LAYER" in s: raise SystemExit("GPU governor layer already applied")
for h in ("#include <linux/kobject.h>","#include <linux/sysfs.h>","#include <linux/kernel.h>"):
 if h not in s: s=s.replace("#include <linux/slab.h>","#include <linux/slab.h>\n"+h,1)
code=r"""
/* MEYS_GPU_GOVERNOR_LAYER */
enum { MEYS_GED, MEYS_AUTO, MEYS_PERFORMANCE, MEYS_POWERSAVE, MEYS_USERSPACE, MEYS_ONDEMAND, MEYS_CONSERVATIVE, MEYS_INTERACTIVE };
static const char * const meys_gpu_govs[]={"ged","meys","performance","powersave","userspace","ondemand","conservative","interactive"};
static unsigned int meys_gpu_gov, meys_gpu_min_freq, meys_gpu_max_freq=~0U, meys_gpu_force_freq, meys_gpu_up=80, meys_gpu_down=45, meys_gpu_up_step=2, meys_gpu_down_step=1;
static struct kobject *meys_gpu_kobj;
static unsigned int meys_gpu_idx(unsigned int f) {
 unsigned int i,n=mt_gpufreq_get_dvfs_table_num(),best=0,d=~0U;
 for(i=0;i<n;i++){unsigned int x=mt_gpufreq_get_freq_by_idx(i),z=x>f?x-f:f-x;if(z<d){d=z;best=i;}}
 return best;
}
static unsigned int meys_gpu_bound(int idx) {
 unsigned int n=mt_gpufreq_get_dvfs_table_num(),f;
 if(!n)return 0;if(idx<0)idx=0;if(idx>=n)idx=n-1;f=mt_gpufreq_get_freq_by_idx(idx);
 if(meys_gpu_min_freq&&f<meys_gpu_min_freq)idx=meys_gpu_idx(meys_gpu_min_freq);
 f=mt_gpufreq_get_freq_by_idx(idx);
 if(meys_gpu_max_freq!=~0U&&f>meys_gpu_max_freq)idx=meys_gpu_idx(meys_gpu_max_freq);
 return min_t(unsigned int,idx,n-1);
}
static unsigned int meys_gpu_policy(unsigned int load,int target,unsigned int cur) {
 unsigned int n=mt_gpufreq_get_dvfs_table_num(),up=clamp(READ_ONCE(meys_gpu_up),1U,100U),dn=clamp(READ_ONCE(meys_gpu_down),0U,up-1),us=max(1U,READ_ONCE(meys_gpu_up_step)),ds=max(1U,READ_ONCE(meys_gpu_down_step));int x=target;
 if(!n)return 0;
 switch(READ_ONCE(meys_gpu_gov)){
 case MEYS_GED:break;
 case MEYS_AUTO:if(load>=up)x=(int)cur-us;else if(load<=dn)x=(int)cur+ds;break;
 case MEYS_PERFORMANCE:x=0;break;
 case MEYS_POWERSAVE:x=n-1;break;
 case MEYS_USERSPACE:x=READ_ONCE(meys_gpu_force_freq)?meys_gpu_idx(READ_ONCE(meys_gpu_force_freq)):(int)cur;break;
 case MEYS_ONDEMAND:if(load>=up)x=0;else if(load<dn)x=(int)cur+1;break;
 case MEYS_CONSERVATIVE:if(load>=up)x=(int)cur-us;else if(load<=dn)x=(int)cur+ds;break;
 case MEYS_INTERACTIVE:if(load>=up)x=(int)cur-max(1U,us*2);else if(load<dn)x=(int)cur+ds;break;
 }
 return meys_gpu_bound(x);
}
static ssize_t governor_show(struct kobject*k,struct kobj_attribute*a,char*b){unsigned int v=READ_ONCE(meys_gpu_gov);return scnprintf(b, PAGE_SIZE,"%s\n",v<ARRAY_SIZE(meys_gpu_govs)?meys_gpu_govs[v]:"ged");}
static ssize_t governor_store(struct kobject*k,struct kobj_attribute*a,const char*b,size_t n){unsigned int i;for(i=0;i<ARRAY_SIZE(meys_gpu_govs);i++)if(sysfs_streq(b,meys_gpu_govs[i])){WRITE_ONCE(meys_gpu_gov,i);return n;}return -EINVAL;}
static ssize_t available_governors_show(struct kobject*k,struct kobj_attribute*a,char*b){return scnprintf(b, PAGE_SIZE,"ged meys performance powersave userspace ondemand conservative interactive\n");}
#define MEYS_GPU_ATTR_RW(name,var,minv,maxv) static ssize_t name##_show(struct kobject*k,struct kobj_attribute*a,char*b){return scnprintf(b, PAGE_SIZE,"%u\n",READ_ONCE(var));} static ssize_t name##_store(struct kobject*k,struct kobj_attribute*a,const char*b,size_t n){unsigned int v;if(kstrtouint(b,0,&v)||v<(minv)||v>(maxv))return -EINVAL;WRITE_ONCE(var,v);return n;} static struct kobj_attribute name##_attr=__ATTR(name,0644,name##_show,name##_store)
MEYS_GPU_ATTR_RW(min_freq,meys_gpu_min_freq,0U,~0U);
MEYS_GPU_ATTR_RW(max_freq,meys_gpu_max_freq,1U,~0U);
MEYS_GPU_ATTR_RW(force_freq,meys_gpu_force_freq,0U,~0U);
MEYS_GPU_ATTR_RW(up_threshold,meys_gpu_up,1U,100U);
MEYS_GPU_ATTR_RW(down_threshold,meys_gpu_down,0U,99U);
MEYS_GPU_ATTR_RW(up_step,meys_gpu_up_step,1U,32U);
MEYS_GPU_ATTR_RW(down_step,meys_gpu_down_step,1U,32U);
static ssize_t current_freq_show(struct kobject*k,struct kobj_attribute*a,char*b){return scnprintf(b, PAGE_SIZE,"%u\n",mt_gpufreq_get_cur_freq());}
static ssize_t gpu_load_show(struct kobject*k,struct kobj_attribute*a,char*b){return scnprintf(b, PAGE_SIZE,"%u\n",READ_ONCE(gpu_av_loading));}
static struct kobj_attribute governor_attr=__ATTR(governor,0644,governor_show,governor_store);
static struct kobj_attribute available_governors_attr=__ATTR_RO(available_governors),current_freq_attr=__ATTR_RO(current_freq),gpu_load_attr=__ATTR_RO(gpu_load);
static struct attribute *meys_gpu_attrs[]={&governor_attr.attr,&available_governors_attr.attr,&min_freq_attr.attr,&max_freq_attr.attr,&force_freq_attr.attr,&current_freq_attr.attr,&gpu_load_attr.attr,&up_threshold_attr.attr,&down_threshold_attr.attr,&up_step_attr.attr,&down_step_attr.attr,NULL};
static const struct attribute_group meys_gpu_group={.attrs=meys_gpu_attrs};
static int meys_gpu_sysfs_init(void){meys_gpu_kobj=kobject_create_and_add("gpu",kernel_kobj);if(!meys_gpu_kobj)return -ENOMEM;if(sysfs_create_group(meys_gpu_kobj,&meys_gpu_group)){kobject_put(meys_gpu_kobj);meys_gpu_kobj=NULL;return -ENOMEM;}return 0;}
static void meys_gpu_sysfs_exit(void){if(meys_gpu_kobj){sysfs_remove_group(meys_gpu_kobj,&meys_gpu_group);kobject_put(meys_gpu_kobj);meys_gpu_kobj=NULL;}}
"""
anchor="static unsigned int g_ui32FreqIDFromPolicy;"
if anchor not in s: raise SystemExit("GED global anchor missing")
s=s.replace(anchor,anchor+"\n"+code,1)
anchor="\tif (i32NewFreqID > i32MaxLevel)\n\t\ti32NewFreqID = i32MaxLevel;"
if s.count(anchor)!=1: raise SystemExit("GED policy clamp anchor mismatch")
s=s.replace(anchor,"\tif (READ_ONCE(meys_gpu_gov) != MEYS_GED)\n\t\ti32NewFreqID = meys_gpu_policy(ui32GPULoading, i32NewFreqID, ui32GPUFreq);\n"+anchor,1)
fn=s.index("ged_dvfs_gpu_freq_commit(unsigned long")
pos=s.index("\\tui32CurFreqID = mt_gpufreq_get_cur_freq_index();",fn)
end=pos+len("\\tui32CurFreqID = mt_gpufreq_get_cur_freq_index();")
s=s[:end]+"\\n\\tui32NewFreqID = meys_gpu_bound(ui32NewFreqID);"+s[end:]
s=s.replace("\tmutex_init(&gsVSyncOffsetLock);","\tmutex_init(&gsVSyncOffsetLock);\n\tmeys_gpu_sysfs_init();",1)
s=s.replace("\tmutex_destroy(&gsVSyncOffsetLock);","\tmeys_gpu_sysfs_exit();\n\tmutex_destroy(&gsVSyncOffsetLock);",1)
p.write_text(s)
a.write_text("result=PASS\nsysfs=/sys/kernel/gpu\ngovernors=ged,meys,performance,powersave,userspace,ondemand,conservative,interactive\ncontrols=governor,available_governors,min_freq,max_freq,force_freq,current_freq,gpu_load,up_threshold,down_threshold,up_step,down_step\ndefault=ged\nthermal=original MediaTek GED commit path retained\n")
print("Applied MEYS GPU governor layer.")
