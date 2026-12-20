#
# Copyright (C) 2019 MediaTek Inc.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See http://www.gnu.org/licenses/gpl-2.0.html for more details.
#

ifeq ($(CONFIG_MACH_MT6781),y)
ccflags-y += -I$(srctree)/drivers/misc/mediatek/thermal/mt6781/inc/mach/
# pbm reuse mt6785 header
ccflags-y += -I$(srctree)/drivers/misc/mediatek/include/mt-plat/$(subst ",,$(CONFIG_MTK_PLATFORM))/include/
ccflags-y += -I$(srctree)/drivers/misc/mediatek/include/mt-plat/$(subst ",,$(CONFIG_MTK_PLATFORM))/include/mach/
ccflags-y += -I$(srctree)/drivers/misc/mediatek/freqhopping/mt6785/
ccflags-y += -I$(srctree)/drivers/watchdog/mediatek/include/
ccflags-y += -I$(srctree)/drivers/watchdog/mediatek/wdt/common/wdt_v2/
endif

ccflags-y += -I$(srctree)/drivers/misc/mediatek/base/power/include/
ccflags-y += -I$(srctree)/drivers/gpu/mediatek/gpufreq/
ccflags-y += -I$(srctree)/drivers/gpu/mediatek/gpufreq/v1/include
ccflags-y += -I$(srctree)/drivers/misc/mediatek/base/power/include/leakage_table_v2/
ccflags-y += -I$(srctree)/drivers/gpu/mediatek/mt-plat/
ccflags-y += -I$(srctree)/drivers/misc/mediatek/include/mt-plat/
ccflags-y += -I$(srctree)/drivers/misc/mediatek/freqhopping/
ccflags-y += -I$(srctree)/drivers/gpu/mediatek/ged/include/
ccflags-y += -I$(srctree)/drivers/clk/mediatek/

ccflags-y += -Wno-unused-variable
ccflags-y += -Wno-unused-function

obj-y += mtk_gpufreq_plat.o

# Keep the MT6781 GPU PLL/DDS translation unit on Fleux's baseline codegen.
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -O3 -mtune=generic -fno-vectorize -fno-slp-vectorize
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -fglobal-isel -Wno-error=global-isel -fbasic-block-address-map
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -enable-misched -mllvm -misched-regpressure=true -mllvm -misched-cluster=true
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -regalloc=greedy -mllvm -split-spill-mode=speed
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -aarch64-enable-ccmp=true -mllvm -aarch64-enable-early-ifcvt=true
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -aarch64-enable-condopt=true -mllvm -aarch64-enable-cond-br-tune=true
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -aarch64-enable-gisel-ldst-postlegal=true
CFLAGS_REMOVE_mtk_gpufreq_plat.o += -flto=thin -fvisibility=default -fsplit-lto-unit

ifeq ($(findstring aging,$(PROJECT_DTB_NAMES)),aging)
	subdir-ccflags-y += -DAGING_LOAD
endif
