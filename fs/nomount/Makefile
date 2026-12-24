# Makefile for NoMount

obj-$(CONFIG_NOMOUNT) += nomount.o
ccflags-y += -std=gnu11 -Wno-declaration-after-statement
# Detect the legacy ->iterate member from the target file_operations ABI.
ifeq ($(shell grep -w iterate $(srctree)/include/linux/fs.h 2>/dev/null | grep -q dir_context && echo 1 || echo 0),1)
ccflags-y += -DNM_HAS_ITERATE
endif
