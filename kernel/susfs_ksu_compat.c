// SPDX-License-Identifier: GPL-2.0
/*
 * Compatibility fallback for Fleux V16 trees that enable the KernelSU
 * SUSFS interface but do not include the matching SUSFS SELinux registry.
 *
 * A real SUSFS implementation, when present, overrides these weak symbols.
 * These fallbacks keep unrelated KernelSU/SUSFS functionality linkable, but
 * explicitly report that the optional SELinux registration hooks are absent.
 */
#include <linux/errno.h>
#include <linux/compiler.h>
#include <linux/printk.h>
#include <linux/types.h>

__weak int susfs_add_sus_avd_allowed_by_type(u32 s_type, u32 t_type,
                                             u32 c_type, u32 orig_avd_allowed)
{
	pr_warn_once("SUSFS: SELinux AV rule registry is unavailable; registration skipped\n");
	return -EOPNOTSUPP;
}

__weak int susfs_add_sus_type(const char *secctx, u32 type_value)
{
	pr_warn_once("SUSFS: SELinux type registry is unavailable; registration skipped\n");
	return -EOPNOTSUPP;
}
