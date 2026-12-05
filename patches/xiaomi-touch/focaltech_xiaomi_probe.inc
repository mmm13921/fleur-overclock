/* Xiaomi Touch Feature controller binding */
#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE
if (!ts_data->fts_tp_class)
	ts_data->fts_tp_class = get_xiaomi_touch_class();
if (ts_data->fts_tp_class) {
	ts_data->fts_touch_dev = device_create(ts_data->fts_tp_class, NULL,
					       0x38, ts_data, "tp_dev");
	if (IS_ERR(ts_data->fts_touch_dev)) {
		ret = PTR_ERR(ts_data->fts_touch_dev);
		ts_data->fts_touch_dev = NULL;
		FTS_ERROR("Failed to create Xiaomi touch device: %d", ret);
		goto err_class_create;
	}
	dev_set_drvdata(ts_data->fts_touch_dev, ts_data);
	memset(&xiaomi_touch_interfaces, 0,
	       sizeof(xiaomi_touch_interfaces));
	xiaomi_touch_interfaces.getModeValue = fts_get_mode_value;
	xiaomi_touch_interfaces.setModeValue = fts_set_cur_value;
	xiaomi_touch_interfaces.resetMode = fts_reset_mode;
	xiaomi_touch_interfaces.getModeAll = fts_get_mode_all;
	fts_init_touchmode_data();
	ret = xiaomitouch_register_modedata(&xiaomi_touch_interfaces);
	if (ret) {
		FTS_ERROR("Failed to register Xiaomi touch callbacks: %d", ret);
		goto err_class_create;
	}
}
#endif
