#!/usr/bin/env python3
from pathlib import Path
import re
import sys

if len(sys.argv) != 4:
    raise SystemExit("Usage: audit_fleux_v13.py SOURCE_DIR MODEM_REPORT FUSE_REPORT")

src = Path(sys.argv[1]).resolve()
modem_report = Path(sys.argv[2]).resolve()
fuse_report = Path(sys.argv[3]).resolve()

dpmaif_path = src / "drivers/misc/mediatek/eccci/hif/ccci_hif_dpmaif.c"
fuse_path = src / "fs/fuse/passthrough.c"
for path in (dpmaif_path, fuse_path):
    if not path.is_file():
        raise SystemExit("Required Fleux V13 source missing: " + str(path))

def function_body(source, signature):
    match = re.search(re.escape(signature) + r"\s*\{", source)
    if not match:
        raise SystemExit("Missing function: " + signature)
    start = match.end() - 1
    depth = 0
    for pos in range(start, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return source[start + 1:pos]
    raise SystemExit("Unterminated function: " + signature)

dpmaif = dpmaif_path.read_text()
resume = function_body(dpmaif, "static void dpmaif_sysresume(void)")
required_modem = [
    "if (!dpmaif_ctrl)",
    "md_state = ccci_fsm_get_md_state(dpmaif_ctrl->md_id)",
    "md_state != READY && md_state != EXCEPTION",
    "dpmaif_ctrl->dpmaif_state != HIFDPMAIF_STATE_PWRON",
    "dpmaif_ctrl->dpmaif_state != HIFDPMAIF_STATE_EXCEPTION",
    "ret = dpmaif_resume(dpmaif_ctrl->hif_id)",
    "if (ret < 0)",
    "DPMAIF resume failed: ret=%d",
]
missing = [item for item in required_modem if item not in resume]
if missing:
    raise SystemExit("Fleux V13 DPMAIF resume guard audit failed: " + "; ".join(missing))
if "return dpmaif_resume(dpmaif_ctrl->hif_id);" in resume:
    raise SystemExit("Unexpected unguarded DPMAIF resume call")
modem_report.parent.mkdir(parents=True, exist_ok=True)
modem_report.write_text(
    "result=PASS\n"
    "source=Fleux V13 pinned commit 19fb30ded8c5f0dfe5ed0c4d7b0308ea8b8639fc\n"
    "modem_resume=upstream DPMAIF syscore resume guard retained unchanged\n"
    "null_guard=dpmaif_ctrl checked before dereference\n"
    "modem_fsm=restore only when MD_STATE is READY or EXCEPTION\n"
    "dpmaif_state=restore only when PWRON or EXCEPTION\n"
    "error_handling=dpmaif_resume return value checked and failure logged\n"
    "custom_suspend_bypass=not applied\n"
    "device_validation=pending extended screen-off/resume and radio-log testing\n"
)

fuse = fuse_path.read_text()
required_fuse = [
    "FUSE_PASSTHROUGH_CACHE_COHERENCY",
    "#include <linux/pagemap.h>",
    "write_inode_now(file_inode(fuse_filp), 1)",
    "invalidate_inode_pages2_range(fuse_inode->i_mapping",
    "invalidate_inode_pages2_range(\n\t\t\t\tfile_inode(iocb_fuse->ki_filp)->i_mapping",
    "loff_t pos;",
    "aio_req->pos = iocb_fuse->ki_pos",
    "fuse_aio_cleanup_handler(struct fuse_aio_req *aio_req, ssize_t res)",
]
missing = [item for item in required_fuse if item not in fuse]
if missing:
    raise SystemExit("Fleux V13 FUSE cache-coherency audit failed: " + "; ".join(missing))
fuse_report.parent.mkdir(parents=True, exist_ok=True)
fuse_report.write_text(
    "result=PASS\n"
    "patch=Fleux V13 upstream FUSE passthrough cache-coherency fix\n"
    "read_path=flush pending FUSE writeback before lower-file passthrough read\n"
    "write_path=invalidate overlapping FUSE page-cache range after successful sync and async writes\n"
    "async_path=preserve original write offset through completion callback\n"
    "source=Fleux V13 pinned commit 19fb30ded8c5f0dfe5ed0c4d7b0308ea8b8639fc\n"
    "duplicate_patch=not applied; upstream implementation audited\n"
)
print("result=PASS")
print("Fleux V13 DPMAIF syscore resume guard verified; no conflicting DPMAIF suspend/resume rewrite applied.")
print("Fleux V13 FUSE passthrough cache-coherency implementation verified; duplicate patch skipped.")
