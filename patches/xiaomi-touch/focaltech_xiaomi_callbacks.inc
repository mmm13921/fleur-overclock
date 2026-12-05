/* 2020.12.21 longcheer yangming add (xiaomi game mode ) start */
#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE

static void fts_init_touchmode_data(void)
{
	int i;

	FTS_INFO("ENTER into");
	/* Touch Game Mode Switch */
	xiaomi_touch_interfaces.touch_mode[Touch_Game_Mode][GET_MAX_VALUE] = 1;
	xiaomi_touch_interfaces.touch_mode[Touch_Game_Mode][GET_MIN_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Game_Mode][GET_DEF_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Game_Mode][SET_CUR_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Game_Mode][GET_CUR_VALUE] = 0;

	/* Active Mode */
	xiaomi_touch_interfaces.touch_mode[Touch_Active_MODE][GET_MAX_VALUE] = 1;
	xiaomi_touch_interfaces.touch_mode[Touch_Active_MODE][GET_MIN_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Active_MODE][GET_DEF_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Active_MODE][SET_CUR_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Active_MODE][GET_CUR_VALUE] = 0;

	/* sensivity */
	xiaomi_touch_interfaces.touch_mode[Touch_UP_THRESHOLD][GET_MAX_VALUE] = 50;
	xiaomi_touch_interfaces.touch_mode[Touch_UP_THRESHOLD][GET_MIN_VALUE] = 35;
	xiaomi_touch_interfaces.touch_mode[Touch_UP_THRESHOLD][GET_DEF_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_UP_THRESHOLD][SET_CUR_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_UP_THRESHOLD][GET_CUR_VALUE] = 0;

	/*  Tolerance */
	xiaomi_touch_interfaces.touch_mode[Touch_Tolerance][GET_MAX_VALUE] = 255;
	xiaomi_touch_interfaces.touch_mode[Touch_Tolerance][GET_MIN_VALUE] = 64;
	xiaomi_touch_interfaces.touch_mode[Touch_Tolerance][GET_DEF_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Tolerance][SET_CUR_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Tolerance][GET_CUR_VALUE] = 0;

	/* edge filter orientation */
	xiaomi_touch_interfaces.touch_mode[Touch_Panel_Orientation][GET_MAX_VALUE] = 3;
	xiaomi_touch_interfaces.touch_mode[Touch_Panel_Orientation][GET_MIN_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Panel_Orientation][GET_DEF_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Panel_Orientation][SET_CUR_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Panel_Orientation][GET_CUR_VALUE] = 0;

	/* edge filter area */
	xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][GET_MAX_VALUE] = 3;
	xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][GET_MIN_VALUE] = 0;
	xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][GET_DEF_VALUE] = 2;
	xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][SET_CUR_VALUE] = 2;
	xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][GET_CUR_VALUE] = 2;

	for (i = 0; i < Touch_Mode_NUM; i++) {
		FTS_INFO("mode:%d, set cur:%d, get cur:%d, def:%d min:%d max:%d",
				i,
				xiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE],
				xiaomi_touch_interfaces.touch_mode[i][GET_CUR_VALUE],
				xiaomi_touch_interfaces.touch_mode[i][GET_DEF_VALUE],
				xiaomi_touch_interfaces.touch_mode[i][GET_MIN_VALUE],
				xiaomi_touch_interfaces.touch_mode[i][GET_MAX_VALUE]);
	}

	return;
}

static int fts_set_cur_value(int fts_mode, int fts_value)
{

	uint8_t fts_game_value[2] = { 0 };
	uint8_t temp_value = 0;
	int ret = 0;
	uint8_t reg_value = 0;
	if (fts_mode >= Touch_Mode_NUM || fts_mode < 0) {
		FTS_ERROR("fts mode is error:%d", fts_mode);
		return -EINVAL;
	} else if (xiaomi_touch_interfaces.touch_mode[fts_mode][SET_CUR_VALUE] >
			xiaomi_touch_interfaces.touch_mode[fts_mode][GET_MAX_VALUE]) {

		xiaomi_touch_interfaces.touch_mode[fts_mode][SET_CUR_VALUE] =
			xiaomi_touch_interfaces.touch_mode[fts_mode][GET_MAX_VALUE];

	} else if (xiaomi_touch_interfaces.touch_mode[fts_mode][SET_CUR_VALUE] <
			xiaomi_touch_interfaces.touch_mode[fts_mode][GET_MIN_VALUE]) {

		xiaomi_touch_interfaces.touch_mode[fts_mode][SET_CUR_VALUE] =
			xiaomi_touch_interfaces.touch_mode[fts_mode][GET_MIN_VALUE];
	}

	xiaomi_touch_interfaces.touch_mode[fts_mode][SET_CUR_VALUE] = fts_value;

	FTS_INFO("fts_mode:%d,fts_vlue:%d", fts_mode, fts_value);

	switch (fts_mode) {
	case Touch_Game_Mode:
		break;
	case Touch_Active_MODE:
		break;
	case Touch_UP_THRESHOLD:
		/* 0,1,2 = default,no hover,strong hover reject */
		temp_value = xiaomi_touch_interfaces.touch_mode[Touch_UP_THRESHOLD][SET_CUR_VALUE];
		if (temp_value > 35 && temp_value <= 40)

			reg_value = 0x28;
		else if (temp_value > 40 && temp_value <= 45)
			reg_value = 0x25;
		else if (temp_value > 45 && temp_value <= 50)
			reg_value = 0x23;
		else
			reg_value = 0x25;

		fts_game_value[0] = 0x81;
		fts_game_value[1] = reg_value;
		break;
	case Touch_Tolerance:
		/* jitter 0,1,2,3,4,5 = default,weakest,weak,mediea,strong,strongest */
		temp_value = xiaomi_touch_interfaces.touch_mode[Touch_Tolerance][SET_CUR_VALUE];
		if (temp_value >= 64 && temp_value <= 128)
			reg_value = 0x70;
		else if (temp_value > 128 && temp_value <= 192)
			reg_value = 0x60;
		else if (temp_value > 192 && temp_value <= 255)
			reg_value = 0x40;
		else
			reg_value = 0x80;

		fts_game_value[0] = 0x85;
		fts_game_value[1] = reg_value;
		break;
	case Touch_Edge_Filter:
		/* filter 0,1,2,3,4,5,6,7,8 = default,1,2,3,4,5,6,7,8 level */
		temp_value = xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][SET_CUR_VALUE];
		if (temp_value == 0)
			reg_value = 0x01;
		else if (temp_value == 1)
			reg_value = 0x02;
		else if (temp_value == 2)
			reg_value = 0x03;
		else if (temp_value == 3)
			reg_value = 0x04;
		else if (temp_value == 4)
			reg_value = 0x00;

		fts_game_value[0] = 0x8D;
		fts_game_value[1] = reg_value;
		break;
	case Touch_Panel_Orientation:
		/* 0,1,2,3 = 0, 90, 180,270 */
		temp_value = xiaomi_touch_interfaces.touch_mode[Touch_Panel_Orientation][SET_CUR_VALUE];
		if (temp_value == 0 || temp_value == 2) {
			reg_value = 0;
		} else if (temp_value == 1) {
			reg_value = 0x01;
		} else if (temp_value == 3) {
			reg_value = 0x02;
		}

		fts_game_value[0] = 0x8C;
		fts_game_value[1] = reg_value;
		break;
	case Touch_Aod_Enable:
		temp_value = xiaomi_touch_interfaces.touch_mode[Touch_Aod_Enable][SET_CUR_VALUE];
		if (temp_value == 1) {
			fts_data->aod_changed = ENABLE;
			FTS_INFO("temp_value:%d,aod_changed:%d",temp_value,fts_data->aod_changed);
		} else {
			fts_data->aod_changed = DISABLE;
			FTS_INFO("temp_value:%d,aod_changed:%d",temp_value,fts_data->aod_changed);
		}
		break;
	default:
		/* Don't support */
		break;

	};

	FTS_INFO("mode:%d, value:%d,temp_value:%d, game value:0x%x,0x%x", fts_mode, fts_value, temp_value, fts_game_value[0],
		 fts_game_value[1]);

	xiaomi_touch_interfaces.touch_mode[fts_mode][GET_CUR_VALUE] =
	    xiaomi_touch_interfaces.touch_mode[fts_mode][SET_CUR_VALUE];
	if (xiaomi_touch_interfaces.touch_mode[Touch_Game_Mode][SET_CUR_VALUE]) {
		ret = fts_write_reg(fts_game_value[0], fts_game_value[1]);
		FTS_INFO("fts_game_value[0]:%d,fts_game_value[1]:%d", fts_game_value[0], fts_game_value[1]);
		if (ret < 0) {
			FTS_ERROR("change game mode fail");
		}
	}

	return 0;
}

static int fts_get_mode_value(int mode, int value_type)
{
	int value = -1;
	if (mode < Touch_Mode_NUM && mode >= 0)
		value = xiaomi_touch_interfaces.touch_mode[mode][value_type];
	else
		FTS_ERROR("don't support\n");

	return value;
}

static int fts_get_mode_all(int mode, int *value)
{
	if (mode < Touch_Mode_NUM && mode >= 0) {
		value[0] = xiaomi_touch_interfaces.touch_mode[mode][GET_CUR_VALUE];
		value[1] = xiaomi_touch_interfaces.touch_mode[mode][GET_DEF_VALUE];
		value[2] = xiaomi_touch_interfaces.touch_mode[mode][GET_MIN_VALUE];
		value[3] = xiaomi_touch_interfaces.touch_mode[mode][GET_MAX_VALUE];
	} else {
		FTS_ERROR("don't support\n");
	}
	FTS_INFO("mode:%d, value:%d:%d:%d:%d", mode, value[0], value[1], value[2], value[3]);

	return 0;
}

static int fts_reset_mode(int mode)
{
	int i = 0;

	FTS_INFO("fts_reset_game_mode enter");

	if (mode < Touch_Mode_NUM && mode > 0) {
		xiaomi_touch_interfaces.touch_mode[mode][SET_CUR_VALUE] =
		    xiaomi_touch_interfaces.touch_mode[mode][GET_DEF_VALUE];
		fts_set_cur_value(mode, xiaomi_touch_interfaces.touch_mode[mode][SET_CUR_VALUE]);
	} else if (mode == 0) {
		for (i = Touch_Mode_NUM-1; i >= 0; i--) {
			xiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE] =
			    xiaomi_touch_interfaces.touch_mode[i][GET_DEF_VALUE];
			fts_set_cur_value(i, xiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE]);
		}
	} else {
		FTS_ERROR("don't support");
	}

	FTS_ERROR("mode:%d", mode);

	return 0;
}
#endif
/* 2020.12.21 longcheer yangming add (xiaomi game mode) end */
