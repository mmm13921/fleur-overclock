from pathlib import Path
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: apply_modem_pm_compat.py SOURCE_DIR")

src = Path(sys.argv[1]).resolve()
dpmaif_path = src / "drivers/misc/mediatek/eccci/hif/ccci_hif_dpmaif.c"

if not dpmaif_path.is_file():
    raise SystemExit("Required MT6781 DPMAIF source is missing: " + str(dpmaif_path))

dpmaif = dpmaif_path.read_text()

def replace_once(text, pattern, replacement, label):
    updated, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise SystemExit("Expected exactly one target for " + label + "; found " + str(count))
    return updated

resume_impl = """static void dpmaif_sysresume(void)
{
	enum MD_STATE md_state;
	int dpmaif_state;
	int ret;

	if (!dpmaif_ctrl) {
		CCCI_ERROR_LOG(-1, TAG, "[%s] dpmaif_ctrl is NULL\\n", __func__);
		return;
	}

	md_state = ccci_fsm_get_md_state(dpmaif_ctrl->md_id);
	dpmaif_state = dpmaif_ctrl->dpmaif_state;

	/*
	 * Keep the original DPMAIF hardware-state gate. Do not gate this
	 * transport restore on MD_STATE: CCCI uses DPMAIF during HS1/HS2
	 * startup/recovery, before the FSM reaches READY.
	 */
	if (dpmaif_state != HIFDPMAIF_STATE_PWRON &&
	    dpmaif_state != HIFDPMAIF_STATE_EXCEPTION) {
		CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
			"[%s] skip restore: dpmaif_state=%d md_state=%d\\n",
			__func__, dpmaif_state, md_state);
		return;
	}

	CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
		"[%s] restore DPMAIF: dpmaif_state=%d md_state=%d\\n",
		__func__, dpmaif_state, md_state);
	ret = dpmaif_resume(dpmaif_ctrl->hif_id);
	if (ret < 0)
		CCCI_ERROR_LOG(dpmaif_ctrl->md_id, TAG,
			"[%s] DPMAIF resume failed: ret=%d\\n", __func__, ret);
}"""

suspend_impl = """static int dpmaif_syssuspend(void)
{
	enum MD_STATE md_state;

	if (!dpmaif_ctrl) {
		CCCI_ERROR_LOG(-1, TAG, "[%s] dpmaif_ctrl is NULL\\n", __func__);
		return 0;
	}

	md_state = ccci_fsm_get_md_state(dpmaif_ctrl->md_id);
	CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
		"[%s] syscore suspend: dpmaif_state=%d md_state=%d\\n",
		__func__, dpmaif_ctrl->dpmaif_state, md_state);
	return dpmaif_suspend(dpmaif_ctrl->hif_id);
}"""

dpmaif = replace_once(
    dpmaif,
    r"static void dpmaif_sysresume\(void\)\s*\{.*?\n\}",
    resume_impl,
    "DPMAIF syscore resume",
)
dpmaif = replace_once(
    dpmaif,
    r"static int dpmaif_syssuspend\(void\)\s*\{.*?\n\}",
    suspend_impl,
    "DPMAIF syscore suspend",
)

if '#include "ccci_fsm.h"' not in dpmaif:
    raise SystemExit("DPMAIF source no longer includes ccci_fsm.h; refusing unsafe patch")

# An MD_STATE resume gate can block DPMAIF during HS1/HS2 handshake.
# Keep FSM state diagnostic-only at the syscore boundary.
dpmaif = replace_once(
    dpmaif,
    r'CCCI_DEBUG_LOG\(0, TAG, "sys_resume no need restore\\n"\);',
    'CCCI_NORMAL_LOG(0, TAG, "sys_resume no restore: power-down flag not set\\n");',
    "DPMAIF resume no-restore diagnostic",
)

dpmaif_path.write_text(dpmaif)
resume_start = dpmaif.index("static void dpmaif_sysresume(void)")
resume_end = dpmaif.index("static int dpmaif_suspend(", resume_start)
resume_body = dpmaif[resume_start:resume_end]
if re.search(r"md_state\\s*!=\\s*(READY|EXCEPTION)", resume_body):
    raise SystemExit("Unsafe MD_STATE gate found in DPMAIF syscore resume")
if "dpmaif_state != HIFDPMAIF_STATE_PWRON" not in resume_body:
    raise SystemExit("Original DPMAIF hardware-state gate is missing")

print("Applied MT6781 DPMAIF syscore NULL-safety and resume diagnostics.")
print("MD_STATE is diagnostic-only; DPMAIF hardware state remains the restore gate.")
