from pathlib import Path
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: apply_modem_pm_compat.py SOURCE_DIR")

src = Path(sys.argv[1]).resolve()
dpmaif_path = src / "drivers/misc/mediatek/eccci/hif/ccci_hif_dpmaif.c"
cldma_path = src / "drivers/misc/mediatek/eccci/hif/ccci_cldma_plat.c"

for path in (dpmaif_path, cldma_path):
    if not path.is_file():
        raise SystemExit("Required MT6781 modem transport source is missing: " + str(path))

def replace_once(text, pattern, replacement, label):
    updated, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise SystemExit("Expected exactly one target for " + label + "; found " + str(count))
    return updated

dpmaif = dpmaif_path.read_text()
cldma = cldma_path.read_text()

if '#include "ccci_fsm.h"' not in dpmaif:
    raise SystemExit("DPMAIF source no longer includes ccci_fsm.h")
if '#include "ccci_fsm.h"' not in cldma:
    raise SystemExit("CLDMA platform source no longer includes ccci_fsm.h")

dpmaif_resume = """static void dpmaif_sysresume(void)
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
	 * Match Fleur 4.14 modem lifecycle semantics at the transport edge:
	 * do not restore a modem that is gated, stopping, or invalid. All
	 * other states, including HS1/HS2 handshake, remain eligible.
	 */
	if (md_state == GATED || md_state == WAITING_TO_STOP ||
	    md_state == INVALID) {
		CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
			"[%s] skip DPMAIF restore: md_state=%d dpmaif_state=%d\\n",
			__func__, md_state, dpmaif_state);
		return;
	}

	/* Preserve the original hardware-state gate. */
	if (dpmaif_state != HIFDPMAIF_STATE_PWRON &&
	    dpmaif_state != HIFDPMAIF_STATE_EXCEPTION) {
		CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
			"[%s] skip DPMAIF restore: hardware state=%d md_state=%d\\n",
			__func__, dpmaif_state, md_state);
		return;
	}

	CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
		"[%s] restore DPMAIF: hardware state=%d md_state=%d\\n",
		__func__, dpmaif_state, md_state);
	ret = dpmaif_resume(dpmaif_ctrl->hif_id);
	if (ret < 0)
		CCCI_ERROR_LOG(dpmaif_ctrl->md_id, TAG,
			"[%s] DPMAIF resume failed: ret=%d\\n", __func__, ret);
}"""

dpmaif_suspend = """static int dpmaif_syssuspend(void)
{
	enum MD_STATE md_state;

	if (!dpmaif_ctrl) {
		CCCI_ERROR_LOG(-1, TAG, "[%s] dpmaif_ctrl is NULL\\n", __func__);
		return 0;
	}

	md_state = ccci_fsm_get_md_state(dpmaif_ctrl->md_id);
	CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
		"[%s] syscore suspend test: dpmaif_state=%d md_state=%d\\n",
		__func__, dpmaif_ctrl->dpmaif_state, md_state);

	/*
	 * EXPERIMENT: keep the AP-side DPMAIF transport out of syscore
	 * suspend while MD1 is active. This isolates the modem suspend path
	 * from the DPMAIF power-down sequence. Gated/stopping/invalid states
	 * remain untouched as before. This may increase suspend power use.
	 */
	if (md_state == GATED || md_state == WAITING_TO_STOP ||
	    md_state == INVALID) {
		CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
			"[%s] skip DPMAIF suspend: inactive md_state=%d\\n",
			__func__, md_state);
		return 0;
	}

	CCCI_NORMAL_LOG(dpmaif_ctrl->md_id, TAG,
		"[%s] TEST skip DPMAIF syscore suspend while MD1 active: md_state=%d\\n",
		__func__, md_state);
	return 0;
}"""

dpmaif = replace_once(dpmaif,
    r"static void dpmaif_sysresume\(void\)\s*\{.*?\n\}",
    dpmaif_resume, "DPMAIF syscore resume")
dpmaif = replace_once(dpmaif,
    r"static int dpmaif_syssuspend\(void\)\s*\{.*?\n\}",
    dpmaif_suspend, "DPMAIF syscore suspend")

# Keep the existing no-restore diagnostic, but make its meaning explicit.
dpmaif = replace_once(
    dpmaif,
    r'CCCI_DEBUG_LOG\(0, TAG, "sys_resume no need restore\\n"\);',
    'CCCI_NORMAL_LOG(0, TAG, "sys_resume no restore: power-down flag not set\\n");',
    "DPMAIF resume no-restore diagnostic",
)

cldma_resume_start = cldma.index("void cldma_plat_resume(unsigned char md_id)")
cldma_resume_end = cldma.index("\n}", cldma_resume_start) + 2
cldma_func = cldma[cldma_resume_start:cldma_resume_end]

old_prefix = """void cldma_plat_resume(unsigned char md_id)
{
	//struct md_sys1_info *md_info = (struct md_sys1_info *)md->private_data;
	//enum MD_STATE md_state = ccci_fsm_get_md_state(md->index);
	int i;
	unsigned long flags;
	unsigned int val = 0;
	dma_addr_t bk_addr = 0;

	CCCI_NORMAL_LOG(md_id, TAG, "%s\\n", __func__);

//	if (md_state == GATED ||
//			md_state == WAITING_TO_STOP ||
//			md_state == INVALID) {
//		CCCI_NORMAL_LOG(md->index, TAG,
//			"Resume no need reset cldma for md_state=%d\\n"
//			, md_state);
//		return;
//	}

	if (cldma_ctrl->cldma_state != HIF_CLDMA_STATE_PWRON)"""
new_prefix = """void cldma_plat_resume(unsigned char md_id)
{
	enum MD_STATE md_state;
	int i;
	unsigned long flags;
	unsigned int val = 0;
	dma_addr_t bk_addr = 0;

	if (!cldma_ctrl) {
		CCCI_ERROR_LOG(md_id, TAG, "[%s] cldma_ctrl is NULL\\n", __func__);
		return;
	}

	md_state = ccci_fsm_get_md_state(md_id);
	CCCI_NORMAL_LOG(md_id, TAG, "[%s] md_state=%d cldma_state=%d\\n",
		__func__, md_state, cldma_ctrl->cldma_state);

	/*
	 * Keep the Fleur 4.14 lifecycle guard. Do not require READY:
	 * HS1/HS2 and recovery states must remain eligible for transport restore.
	 */
	if (md_state == GATED || md_state == WAITING_TO_STOP ||
	    md_state == INVALID) {
		CCCI_NORMAL_LOG(md_id, TAG,
			"[%s] skip CLDMA restore: md_state=%d\\n",
			__func__, md_state);
		return;
	}

	if (cldma_ctrl->cldma_state != HIF_CLDMA_STATE_PWRON)"""
if old_prefix not in cldma_func:
    raise SystemExit("Expected CLDMA resume prologue not found; refusing partial patch")
cldma_func = cldma_func.replace(old_prefix, new_prefix, 1)
cldma = cldma[:cldma_resume_start] + cldma_func + cldma[cldma_resume_end:]

# Static guards: blocked FSM states only; no READY/EXCEPTION-only gate.
dp_start = dpmaif.index("static void dpmaif_sysresume(void)")
dp_end = dpmaif.index("static int dpmaif_suspend(", dp_start)
dp_body = dpmaif[dp_start:dp_end]
dp_suspend_start = dpmaif.index("static int dpmaif_syssuspend(void)")
dp_suspend_end = dpmaif.index("\n}", dp_suspend_start) + 2
dp_suspend_body = dpmaif[dp_suspend_start:dp_suspend_end]
cl_start = cldma.index("void cldma_plat_resume(unsigned char md_id)")
cl_end = cldma.index("\n}", cl_start) + 2
cl_body = cldma[cl_start:cl_end]

for label, body in (("DPMAIF", dp_body), ("CLDMA", cl_body)):
    for state in ("GATED", "WAITING_TO_STOP", "INVALID"):
        if not re.search(r"md_state\s*==\s*" + state + r"\b", body):
            raise SystemExit(label + " resume is missing FSM guard: " + state)
    if re.search(r"md_state\s*==\s*(READY|EXCEPTION)\b", body):
        raise SystemExit(label + " resume has an unsafe READY/EXCEPTION-only gate")

if "dpmaif_state != HIFDPMAIF_STATE_PWRON" not in dp_body:
    raise SystemExit("Original DPMAIF hardware-state gate is missing")
if "cldma_ctrl->cldma_state != HIF_CLDMA_STATE_PWRON" not in cl_body:
    raise SystemExit("Original CLDMA hardware-state gate is missing")
if "!dpmaif_ctrl" not in dp_body or "!cldma_ctrl" not in cl_body:
    raise SystemExit("NULL-safety guard is missing")

if "!dpmaif_ctrl" not in dp_suspend_body:
    raise SystemExit("DPMAIF syscore suspend is missing its NULL guard")
if "ccci_fsm_get_md_state" not in dp_suspend_body:
    raise SystemExit("DPMAIF syscore suspend is missing its modem FSM read")
for state in ("GATED", "WAITING_TO_STOP", "INVALID"):
    if not re.search(r"md_state\s*==\s*" + state + r"\b", dp_suspend_body):
        raise SystemExit("DPMAIF syscore suspend is missing FSM exclusion: " + state)
if "TEST skip DPMAIF syscore suspend while MD1 active" not in dp_suspend_body:
    raise SystemExit("Experimental active-MD1 DPMAIF suspend bypass is missing")
if "return dpmaif_suspend(dpmaif_ctrl->hif_id);" in dp_suspend_body:
    raise SystemExit("Experimental DPMAIF syscore suspend bypass is incomplete")

dpmaif_path.write_text(dpmaif)
cldma_path.write_text(cldma)

print("Applied MT6781 DPMAIF and CLDMA syscore NULL-safety.")
print("Applied Fleur 4.14 FSM lifecycle guard to DPMAIF and CLDMA resume.")
print("TEST: DPMAIF syscore suspend is bypassed while MD1 is active; inactive FSM states remain skipped.")
print("GATED/WAITING_TO_STOP/INVALID are skipped; HS1/HS2 and recovery states remain eligible.")
print("Original DPMAIF/CLDMA resume hardware-state gates and per-HIF ownership are preserved.")
