# Xiaomi Touch Feature

Imported the Xiaomi Touch Feature framework from the Fleur 4.14 reference tree into the Fleux 4.19 build.

- Registers the xiaomi-touch misc device and touch_dev sysfs class device.
- Exposes the Xiaomi mode interface and palm-sensor sysfs attribute.
- Adds Kconfig/Makefile registration and the MT6781 device-tree platform node.
- Enabled only in the dedicated Xiaomi Touch test branch.

Important: this is the framework layer. The Focaltech controller must register mode callbacks through xiaomitouch_register_modedata() for game mode, edge filter, report rate, palm sensor, and related controls to operate. Controller-level functionality must be verified separately against the Fleux 4.19 Focaltech source and on-device.
