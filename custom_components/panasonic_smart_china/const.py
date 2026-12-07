DOMAIN = "panasonic_smart_china"

CONF_USR_ID = "usrId"
CONF_DEVICE_ID = "deviceId"
CONF_TOKEN = "token"
CONF_SSID = "SSID"
CONF_DEVICE_SUBTYPE = "device_subtype"
CONF_DEV_SUB_TYPE_ID = "devSubTypeId"
CONF_DEVICE_TOKEN_OVERRIDE = "device_token_override"
CONF_FAMILY_ID = "familyId"
CONF_REAL_FAMILY_ID = "realFamilyId"
CONF_DEVICES = "devices"
CONF_DEVICE_NAME = "device_name"

# One config entry per Panasonic account (v1.8.0+).
ACCOUNT_UNIQUE_ID_PREFIX = "panasonic_account_"

# Cloud auth failures that mean the SSID/session was kicked or expired.
AUTH_ERROR_CODES = frozenset({"4102", "3003", "3004"})

# Minimum seconds between silent re-logins triggered by runtime self-healing.
# Re-login kicks the previous cloud session (e.g. the phone app), so it must
# stay rare. One login refreshes the shared account session for every device.
RELOGIN_COOLDOWN_SECONDS = 300

ERV_DEVICE_CATEGORY = "0800"
ERV_DEVICE_CATEGORY_ALT = "0850"
DEVICE_SUBTYPE_SMALL_ERV = "SMALLERV"
DEVICE_SUBTYPE_MID_ERV = "MIDERV"
DEVICE_SUBTYPE_MID_ERV_DEHUMID = "MIDERV_DEHUMID"
DEVICE_SUBTYPE_DC_ERV = "DCERV"
DEVICE_SUBTYPE_NEW_DC_ERV = "NEWDCERV"
DEVICE_SUBTYPE_LD5C = "LD5C"
DEVICE_SUBTYPE_LD6C = "LD6C"
# smallErvSec (FV-25ZM2C, 2nd-gen mini ERV, category 0800). The cloud has no
# ADevGetStatusSmallErvSec endpoint; the unit answers on the DCERV endpoints
# with the full DCERV bean, so the score-based probe always picked DCERV and
# showed the wrong air volume (airVo is 1=低 / 3=高 like SmallERV). The
# protocol is pinned by devSubTypeId instead of probed.
DEVICE_SUBTYPE_SMALL_ERV_SEC = "SMALLERVSEC"
# CABINET-* (FY-50ZR1C etc.): cabinet-style floor-placed ERV. Control state
# (runSta/runM/airVo/holM/windPath) lives only in the device-list statusAll
# cache; live outdoor sensors come from ADevGetStatusMidERV. Ported from
# jimmy-tsui fork 1.7.8–1.7.10 (InfoFloorPlacedERV SET verified live).
DEVICE_SUBTYPE_CABINET = "CABINET"
# ERV-* (FV-09ZVDH1C etc., devSubTypeId "ERV-01"): wall/ceiling ERV with the
# same Info-family long camelCase statusAll as CABINET, but its own official
# web control page (0800/ERV-01) and SET endpoint ADevSetStatusInfoERV.
# Before this subtype existed it was misdetected as CABINET (issue #8):
# status reads worked, every SET returned a todoId but the unit ignored it.
DEVICE_SUBTYPE_ERV = "ERV"
# AUTO = device not matched by devSubTypeId or statusAll signature at config
# time; the runtime probe loop in the coordinator will converge on a real
# protocol on the first fetch and persist it back to the config entry.
DEVICE_SUBTYPE_AUTO = "AUTO"

PRESET_LOW = "low"
PRESET_MEDIUM = "medium"
PRESET_HIGH = "high"

RUN_MODE_HEAT_EXCHANGE = "热交换"
RUN_MODE_EXTERNAL_CIRCULATION = "外循环"
RUN_MODE_INTERNAL_CIRCULATION = "内循环"
RUN_MODE_SLEEP = "睡眠"
RUN_MODE_AUTO_ECO = "自动ECO"
RUN_MODE_DEHUMID = "除湿"
RUN_MODE_SILENT = "静音"
RUN_MODE_NORMAL_VENTILATION = "普通换气"
RUN_MODE_MIXED_AIR = "混风"
RUN_MODE_DISINFECT = "消毒"

SMALL_ERV_PRESET_TO_AIR_VOLUME = {
    PRESET_LOW: 1,
    PRESET_HIGH: 3,
}

MID_ERV_PRESET_TO_AIR_VOLUME = {
    PRESET_LOW: 1,
    PRESET_MEDIUM: 2,
    PRESET_HIGH: 3,
}

DC_ERV_PRESET_TO_AIR_VOLUME = {
    PRESET_LOW: 0,
    PRESET_HIGH: 1,
}

SMALL_ERV_AIR_VOLUME_TO_PRESET = {
    1: PRESET_LOW,
    3: PRESET_HIGH,
}

MID_ERV_AIR_VOLUME_TO_PRESET = {
    1: PRESET_LOW,
    2: PRESET_MEDIUM,
    3: PRESET_HIGH,
}

DC_ERV_AIR_VOLUME_TO_PRESET = {
    0: PRESET_LOW,
    1: PRESET_HIGH,
}

MID_ERV_RUN_MODE_TO_OPTION = {
    0: RUN_MODE_HEAT_EXCHANGE,
    1: RUN_MODE_EXTERNAL_CIRCULATION,
    2: RUN_MODE_INTERNAL_CIRCULATION,
    3: RUN_MODE_SLEEP,
    4: RUN_MODE_AUTO_ECO,
}

MID_ERV_OPTION_TO_RUN_MODE = {
    option: mode for mode, option in MID_ERV_RUN_MODE_TO_OPTION.items()
}

DEHUMID_MID_ERV_RUN_MODE_TO_OPTION = {
    54: RUN_MODE_DEHUMID,
}

DEHUMID_MID_ERV_OPTION_TO_RUN_MODE = {
    option: mode for mode, option in DEHUMID_MID_ERV_RUN_MODE_TO_OPTION.items()
}

# LD5C (FY-25ZDP1C) run modes confirmed by real-device capture
# (mcdona1d/rudyll community probes): 0=热交换, 2=内循环, 5=外循环.
# Unlike MidERV there is no sleep or auto-ECO mode on this model.
LD5C_RUN_MODE_TO_OPTION = {
    0: RUN_MODE_HEAT_EXCHANGE,
    2: RUN_MODE_INTERNAL_CIRCULATION,
    5: RUN_MODE_EXTERNAL_CIRCULATION,
}

LD5C_OPTION_TO_RUN_MODE = {
    option: mode for mode, option in LD5C_RUN_MODE_TO_OPTION.items()
}

# LD6C run modes from Panasonic App's Ld6cBeanConvert (rudyll repo, 2026-08-08).
# Unlike MidERV/DCERV there is no sleep mode; disinfect is unique to LD6C.
LD6C_RUN_MODE_TO_OPTION = {
    1: RUN_MODE_HEAT_EXCHANGE,
    4: RUN_MODE_INTERNAL_CIRCULATION,
    6: RUN_MODE_AUTO_ECO,
    7: RUN_MODE_DISINFECT,
}

LD6C_OPTION_TO_RUN_MODE = {
    option: mode for mode, option in LD6C_RUN_MODE_TO_OPTION.items()
}

# LD6C air volume (Ld6cBeanConvert): 0=静音, 1=低, 2=高.
LD6C_PRESET_TO_AIR_VOLUME = {
    PRESET_LOW: 1,
    PRESET_HIGH: 2,
}

LD6C_AIR_VOLUME_TO_PRESET = {
    1: PRESET_LOW,
    2: PRESET_HIGH,
}

LD6C_AIR_VOLUME_STEPS = [0, 1, 2]

# CABINET air volume is 1-5 on the official 0800/CABINET web control page,
# whose constants name FY-70ZR1C, FY-50ZR1C and FY-RZ50R1 and whose panel
# shows five speed buttons (1档..5档). The previous 3-step list made 4/5
# unreachable and capped HA percentages at 60% (issue #10).
CABINET_PRESET_TO_AIR_VOLUME = {
    PRESET_LOW: 1,
    PRESET_MEDIUM: 3,
    PRESET_HIGH: 5,
}

CABINET_AIR_VOLUME_TO_PRESET = {
    1: PRESET_LOW,
    3: PRESET_MEDIUM,
    5: PRESET_HIGH,
}

CABINET_AIR_VOLUME_STEPS = [1, 2, 3, 4, 5]

# Official 0800/CABINET-01..02 control_panel.js renders exactly four mode
# buttons: 0 热交换 / 2 内循环 / 4 自动ECO / 6 静音. Index 1 (外循环) is an
# empty slot in both read arrays; 3 睡眠 appears only in one read/display
# array, has no button, and the cloud drops SET runningMode=3 (issue #13).
# Keep 3 in the read map so a panel/remote-set sleep still displays, but do
# not derive the writable map from it.
CABINET_RUN_MODE_TO_OPTION = {
    0: RUN_MODE_HEAT_EXCHANGE,
    2: RUN_MODE_INTERNAL_CIRCULATION,
    3: RUN_MODE_SLEEP,
    4: RUN_MODE_AUTO_ECO,
    6: RUN_MODE_SILENT,
}

CABINET_OPTION_TO_RUN_MODE = {
    RUN_MODE_HEAT_EXCHANGE: 0,
    RUN_MODE_INTERNAL_CIRCULATION: 2,
    RUN_MODE_AUTO_ECO: 4,
    RUN_MODE_SILENT: 6,
}

# Silent mode locks the fan speed. The official page disables the speed
# buttons and displays 1 for FY-70ZR1C (CABINET-01) and 2 for FY-50ZR1C
# (CABINET-02); send the explicitly tested 1 so HA's optimistic speed and
# the device agree (issue #13).
CABINET_RUN_MODE_LINKED_CHANGES = {
    6: {"airVo": 1},
}

# ERV-01 run modes from the official 0800/ERV-01 control_panel.js. There is
# no 1 (external circulation) on this model.
ERV_RUN_MODE_TO_OPTION = {
    0: RUN_MODE_HEAT_EXCHANGE,
    2: RUN_MODE_INTERNAL_CIRCULATION,
    3: RUN_MODE_SLEEP,
    4: RUN_MODE_AUTO_ECO,
}

ERV_OPTION_TO_RUN_MODE = {
    option: mode for mode, option in ERV_RUN_MODE_TO_OPTION.items()
}

# The official page sends airVolume=1 together with runningMode=3 (sleep).
ERV_RUN_MODE_LINKED_CHANGES = {
    3: {"airVo": 1},
}

# ERV-01 is a 3-speed model (1弱/2中/3强). Keep this list separate from
# CABINET's so widening the cabinet family to five speeds cannot turn ERV-01
# into a 5-speed device (shared-constant leak guard, issue #10).
ERV_AIR_VOLUME_STEPS = [1, 2, 3]

DC_ERV_RUN_MODE_TO_OPTION = {
    48: RUN_MODE_HEAT_EXCHANGE,
    49: RUN_MODE_SILENT,
    50: RUN_MODE_NORMAL_VENTILATION,
    51: RUN_MODE_INTERNAL_CIRCULATION,
    52: RUN_MODE_MIXED_AIR,
    53: RUN_MODE_AUTO_ECO,
    # Some firmware reports the read-side values as 0-5.
    0: RUN_MODE_HEAT_EXCHANGE,
    1: RUN_MODE_SILENT,
    2: RUN_MODE_NORMAL_VENTILATION,
    3: RUN_MODE_INTERNAL_CIRCULATION,
    4: RUN_MODE_MIXED_AIR,
    5: RUN_MODE_AUTO_ECO,
}

DC_ERV_OPTION_TO_RUN_MODE = {
    RUN_MODE_HEAT_EXCHANGE: 48,
    RUN_MODE_SILENT: 49,
    RUN_MODE_NORMAL_VENTILATION: 50,
    RUN_MODE_INTERNAL_CIRCULATION: 51,
    RUN_MODE_MIXED_AIR: 52,
    RUN_MODE_AUTO_ECO: 53,
}

SMALL_ERV_AIR_VOLUME_STEPS = [1, 3]
MID_ERV_AIR_VOLUME_STEPS = [1, 2, 3]
DC_ERV_AIR_VOLUME_STEPS = [0, 1]

SMALL_ERV_SIGNATURE_KEYS = {
    "filSet",
    "oaFilExPM",
}

MID_ERV_SIGNATURE_KEYS = {
    "runM",
    "preM",
    "autoSen",
    "coldF",
    "saSet",
    "HeatM",
}

DEHUMID_MID_ERV_SIGNATURE_KEYS = {
    "runM",
    "dehumid",
}

DC_ERV_SIGNATURE_KEYS = {
    "preSet",
    "pmSen",
    "coSen",
    "tvSen",
    "userSupWind",
    "userExhWind",
    "aircJoi",
    "saPMC",
    "saTeC",
    "raCO2C",
    "raTVC",
    "oaFilExTL",
    "saFilExTL",
    "raFilExTL",
}

# LD5C devices report control fields with different names in the device-list
# statusAll payload (runningStatus/runningMode/airVolume). After the runtime
# field mapping these become runSta/runM/airVo, which is what the entity code
# consumes, so the signature keys are checked against the mapped result.
LD5C_SIGNATURE_KEYS = {
    "runSta",
    "runM",
    "airVo",
}

# LD6C (e.g. FV-50ZDP2C, issue #4): full-fat old-protocol ERV with its own
# ADevGetStatusLD6C GET endpoint returning 134 short-name fields. Signature
# keys are fields ONLY present in LD6C responses - generic short names like
# runSta/runM/airVo or DCERV-shared names (coSen/userSupWind/aircJoi) would
# misclassify LD6C as DCERV (the v1.7.2 short-name collision lesson).
LD6C_SIGNATURE_KEYS = {
    "airBind",
    "autoAirVo",
    "breathLight",
    "co2Re",
    "co2Sen",
    "disinfectAirVo",
    "engySa",
    "heatM",
    "hotAirVo",
    "humidSet",
    "linkStatus",
    "loopAirVo",
    "nanoe",
    "remRunM",
    "saFilSet",
    "slfOutW",
    "slfSendW",
    "venAirVo",
    "winDir",
    "winP",
    "raCo2C",
    "raTvC",
}

# NEWDCERV (App NewDevSetBean family): shares DCERV's run-mode/air-volume
# enums but uses its own SET bean and GET endpoint (ADevGetStatusNewDCERV,
# verified alive 2026-08-08). Signature keys are fields only the NewDCERV
# bean carries (pmFstFilCl/pmFstFilEx/returnInFilEx/InLoopFilEx), so it never
# collides with DCERV's coSen/userSupWind/aircJoi keys nor LD6C's co2Sen.
NEW_DCERV_SIGNATURE_KEYS = {
    "pmFstFilCl",
    "pmFstFilEx",
    "returnInFilEx",
    "InLoopFilEx",
}

# CABINET-* (FY-50ZR1C etc.): long camelCase statusAll names. Includes the
# LD5C-shared subset plus cabinet-unique fields so runtime probe scoring
# beats LD5C (15 keys) when InfoLD5C returns statusAll-like fields.
CABINET_SIGNATURE_KEYS = {
    "runningStatus",
    "runningMode",
    "airVolume",
    "holidayMode",
    "windPath",
    "pPressureMode",
    "oaFilterClCycle",
    "oaFilterExCycle",
    "oaFilterExTimeLeft",
    "saFilterExTimeLeft",
    "raCO2Cur",
    "raCO2Max",
    "raPM25Cur",
    "raPM25Max",
    "raTempCur",
    "raTempMax",
    "raHumidityCur",
}

SENSOR_KEYS_BY_SUBTYPE = {
    # smallErvSec: indoor temperature from the wired controller plus the three
    # filter countdowns in hours. Outdoor/supply/return AQ fields come back as
    # 255/65535 sentinels on this unit, so they are not exposed.
    DEVICE_SUBTYPE_SMALL_ERV_SEC: ("raTeC", "oaFilExTL", "saFilExTL", "raFilExTL"),
    DEVICE_SUBTYPE_DC_ERV: (
        "oaPMC",
        "saPMC",
        "raPMC",
        "oaHumC",
        "raHumC",
        "oaTeC",
        "saTeC",
        "raTeC",
        "raCO2C",
        "raTVC",
        "oaFilExTL",
        "saFilExTL",
        "raFilExTL",
    ),
    # LD5C (FY-25ZDP1C) only reports outdoor sensors + return-filter life;
    # the rest of the Info/MidERV response fields are invalid sentinels
    # (65535/255/127) on this model, so only expose what actually exists
    # (v1.7.5, issue #1).
    DEVICE_SUBTYPE_LD5C: (
        "oaPMC",
        "oaHumC",
        "oaTeC",
        "raFilExTL",
    ),
    # LD6C (FV-50ZDP2C, issue #4): ADevGetStatusLD6C returns real readings
    # for outdoor sensors + filter lives; supply/return air PM2.5, CO2, TVOC
    # and humidity are invalid sentinels on this model.
    DEVICE_SUBTYPE_LD6C: (
        "oaPMC",
        "oaTeC",
        "oaHumC",
        "oaFilExTL",
        "saFilExTL",
        "raFilExTL",
        "resFilExTL",
    ),
    # NEWDCERV shares the DCERV sensor vocabulary; whitelist the outdoor +
    # filter-life set (invalid sentinels filtered per-field at read time).
    DEVICE_SUBTYPE_NEW_DC_ERV: (
        "oaPMC",
        "oaTeC",
        "oaHumC",
        "oaFilExTL",
        "saFilExTL",
        "raFilExTL",
    ),
    # CABINET-* (FY-50ZR1C): live outdoor sensors from MidERV GET plus extra
    # sensors mapped from statusAll. SaHumC/SaPMC/TVOC are sentinels on this
    # model and are left off the whitelist so unknown entities are not created.
    DEVICE_SUBTYPE_CABINET: (
        "oaPMC",
        "oaTeC",
        "oaHumC",
        "raPMC",
        "raTeC",
        "raHumC",
        "saTeC",
        "raCO2C",
        "oaFilExTL",
        "saFilExTL",
        "raFilExTL",
    ),
    # ERV-* (FV-09ZVDH1C): outdoor sensors + raFilExTL from MidERV GET, the
    # rest from statusAll. saHumidityCur is a 255 sentinel and there is no
    # outdoor filter (oaFilterExTimeLeft=65535), so both are left off.
    DEVICE_SUBTYPE_ERV: (
        "oaPMC",
        "oaTeC",
        "oaHumC",
        "raPMC",
        "raTeC",
        "raHumC",
        "saPMC",
        "saTeC",
        "saFilExTL",
        "raFilExTL",
    ),
}

# Protocol sentinels are field-specific: 255 can be a valid PM2.5 reading, while
# it is an invalid humidity/TVOC value.
SENSOR_INVALID_VALUES = {
    "oaPMC": frozenset({65535}),
    "saPMC": frozenset({65535}),
    "raPMC": frozenset({65535}),
    "oaHumC": frozenset({255}),
    "saHumC": frozenset({255}),
    "raHumC": frozenset({255}),
    "oaTeC": frozenset({127, 255}),
    "saTeC": frozenset({127, 255}),
    "raTeC": frozenset({127, 255}),
    "raCO2C": frozenset({65535}),
    "raTVC": frozenset({255}),
    "oaFilExTL": frozenset({65535}),
    "saFilExTL": frozenset({65535}),
    "raFilExTL": frozenset({65535}),
    "resFilExTL": frozenset({65535}),
    "resFilClTL": frozenset({65535}),
}

DEFAULT_SMALL_ERV_PARAMS = {
    "runSta": 0,
    "airVo": 1,
    "filSet": 0,
    "tMin4": 255,
    "tSet5": 255,
    "oaFilExPM": 255,
    "tWeek2": 255,
    "tH5": 255,
    "holM": 255,
    "tSet3": 255,
    "tWeek1": 255,
    "tSta6": 255,
    "tH6": 255,
    "tSta4": 255,
    "tSta1": 255,
    "tSta3": 255,
    "tSet6": 255,
    "saFilEx": 255,
    "tH2": 255,
    "tMin6": 255,
    "tMin5": 255,
    "tWeek3": 255,
    "tH4": 255,
    "tMin3": 255,
    "tH1": 255,
    "tSta2": 255,
    "tSta5": 255,
    "tH3": 255,
    "tWeek6": 255,
    "tMin1": 255,
    "tWeek5": 255,
    "tWeek4": 255,
    "tMin2": 255,
    "tSet2": 255,
    "tSet4": 255,
    "tSet1": 255,
}

DEFAULT_MID_ERV_PARAMS = {
    "runSta": 0,
    "runM": 255,
    "airVo": 255,
    "preM": 255,
    "holM": 255,
    "autoSen": 255,
    "coldF": 255,
    "saSet": 255,
    "HeatM": 255,
    "oaFilCl": 255,
    "raFilCl": 255,
    "raFilEx": 255,
    "saFilCl": 255,
    "oaFilEx": 255,
    "saFilEx": 255,
    "tOnH": 127,
    "tOnMin": 127,
    "tOnSta": 255,
    "tOffH": 127,
    "tOffMin": 127,
    "tOffSta": 255,
}

# MidERV control requests use sentinel values for fields that should not change.
# Unlike status defaults, runSta=255 means "keep the current power state".
MID_ERV_CONTROL_PARAMS = {
    **DEFAULT_MID_ERV_PARAMS,
    "runSta": 255,
}

DEFAULT_DEHUMID_MID_ERV_PARAMS = {
    "runSta": 0,
    "runM": 54,
}

# LD5C (FY-25ZDP1C) control state is reported by the device-list statusAll
# payload under runningStatus/runningMode/airVolume; sensors come from the
# MidERV endpoint. DEFAULT_LD5C_PARAMS uses the internal (mapped) names.
DEFAULT_LD5C_PARAMS = {
    "runSta": 0,
    "runM": 255,
    "airVo": 255,
    "holM": 255,
    "windPath": 0,
    "preSet": 255,
    "autoSen": 255,
    "heatingMode": 255,
    "alarmStatus": 0,
}

# LD5C control requests mirror the official Panasonic web control page
# (https://app.psmartcloud.com/ca/cn/0800/LD5C/index.html,
# js/common/api_utility.js): endpoint ADevSetStatusInfoLD5C, long camelCase
# field names, full bean with 255 = keep current (127 for timer hh/mm), only
# the target field changed per request. Short MidERV-style names
# (runSta/runM/airVo) sent to the MidERV set endpoint are silently ignored
# by the cloud for this device family (issue #1, v1.7.3).
LD5C_SET_DEFAULT_PARAMS = {
    "runningStatus": 255,
    "runningMode": 255,
    "airVolume": 255,
    "heatingMode": 255,
    "pPressureMode": 255,
    "holidayMode": 255,
    "autoSensitivity": 255,
    "oaFilterExist": 255,
    "saFilterClCycle": 255,
    "oaFilterClCycle": 255,
    "saFilterExCycle": 255,
    "oaFilterExCycle": 255,
    "saFilterExist": 255,
    "onTimerSetting": 255,
    "onTimerHour": 127,
    "onTimerMinute": 127,
    "offTimerSetting": 255,
    "offTimerHour": 127,
    "offTimerMinute": 127,
}

# Internal (status) field name -> wire (set payload) field name for LD5C.
LD5C_SET_FIELD_NAME_MAP = {
    "runSta": "runningStatus",
    "runM": "runningMode",
    "airVo": "airVolume",
    "holM": "holidayMode",
    "windPath": "windPath",
}

# Identity (usrId/deviceId/token) is sent at the top level of the request
# body for the Info-family endpoints, matching the official web page.
LD5C_SAFE_CONTROL_KEYS = [
    *LD5C_SET_DEFAULT_PARAMS.keys(),
]

# Field names used by the LD5C Info endpoints (ADevGetStatusInfoLD5C / the
# device-list statusAll payload), mapped to the internal names the entity code
# consumes. Extended in v1.7.4 to cover the full sensor set returned by the
# live Info GET endpoint.
LD5C_STATUS_ALL_FIELD_MAP = {
    "runningStatus": "runSta",
    "runningMode": "runM",
    "airVolume": "airVo",
    "holidayMode": "holM",
    "windPath": "windPath",
    "heatingMode": "heatingMode",
    "oaPM25Cur": "oaPMC",
    "saPM25Cur": "saPMC",
    "raPM25Cur": "raPMC",
    "oaTempCur": "oaTeC",
    "saTempCur": "saTeC",
    "raTempCur": "raTeC",
    "oaHumidityCur": "oaHumC",
    "raHumidityCur": "raHumC",
    "saHumidityCur": "saHumC",
}

# CABINET-* statusAll field map. Control fields ONLY exist in statusAll
# (MidERV GET returns sensors/timers but not power/run-mode/air-volume on
# this family). Outdoor sensors + raFilExTL are NOT remapped so live MidERV
# readings are not overwritten by statusAll sentinels. Extra unique keys
# (oaFilterClCycle/oaFilterExCycle/raCO2Max/raPM25Max) exist so the probe
# score beats LD5C's 15-key Info map.
CABINET_STATUS_ALL_FIELD_MAP = {
    "runningStatus": "runSta",
    "runningMode": "runM",
    "airVolume": "airVo",
    "holidayMode": "holM",
    "windPath": "windPath",
    "pPressureMode": "pPressureMode",
    "heatingMode": "HeatM",
    "oaFilterClCycle": "oaFilterClCycle",
    "oaFilterExCycle": "oaFilterExCycle",
    "oaFilterExTimeLeft": "oaFilExTL",
    "saFilterExTimeLeft": "saFilExTL",
    "raPM25Cur": "raPMC",
    "raCO2Cur": "raCO2C",
    "raTempCur": "raTeC",
    "raHumidityCur": "raHumC",
    "saTempCur": "saTeC",
    "raCO2Max": "raCO2Max",
    "raPM25Max": "raPM25Max",
}

DEFAULT_CABINET_PARAMS = {
    "runSta": 0,
    "runM": 255,
    "airVo": 255,
    "holM": 255,
    "windPath": 0,
    "pPressureMode": 255,
    "HeatM": 255,
    "oaFilExTL": 255,
    "saFilExTL": 255,
    "raFilExTL": 255,
}

# Info-family SET bean for ADevSetStatusInfoFloorPlacedERV. Long camelCase,
# 255 = keep, timer hour/minute 127 = keep, identity at body top level.
# This is the full 23-field bean from the official 0800/CABINET page
# (js/common/api_utility.js). The cloud accepts the old 7-field subset with
# HTTP 200 + todoId but never delivers it to the device; HAR-confirmed on the
# cabinet family (issue #10).
CABINET_SET_DEFAULT_PARAMS = {
    "runningStatus": 255,
    "runningMode": 255,
    "airVolume": 255,
    "heatingMode": 255,
    "pPressureMode": 255,
    "nanoe": 255,
    "airDirection": 255,
    "holidayMode": 255,
    "PM25AutoSensitivity": 255,
    "CO2AutoSensitivity": 255,
    "oaFilterExist": 255,
    "saFilterClCycle": 255,
    "oaFilterClCycle": 255,
    "saFilterExCycle": 255,
    "oaFilterExCycle": 255,
    "saFilterExist": 255,
    "onTimerSetting": 255,
    "onTimerHour": 127,
    "onTimerMinute": 127,
    "offTimerSetting": 255,
    "offTimerHour": 127,
    "offTimerMinute": 127,
    "panelLockSetting": 255,
}

CABINET_SET_FIELD_NAME_MAP = {
    "runSta": "runningStatus",
    "runM": "runningMode",
    "airVo": "airVolume",
    "holM": "holidayMode",
    "windPath": "airDirection",
    "pPressureMode": "pPressureMode",
    "HeatM": "heatingMode",
}

# The cloud validates the Referer against the official cabinet web page.
# Without it, SET returns HTTP 200 + todoId but the device never acts
# (HAR-confirmed, jimmy-tsui fork 1.7.13). Use the device's own devSubTypeId
# page (CABINET-01 for FY-70ZR1C, CABINET-02 for FY-50ZR1C); the generic
# CABINET page is the fallback when older entries have no stored subtype.
CABINET_REFERER_TEMPLATE = (
    "https://app.psmartcloud.com/ca/cn/0800/{dev_type}/index.html"
    "?deviceId={device_id}&usrId={usr_id}&SSID={ssid}"
    "&devType={dev_type}&deviceName={device_name}"
)

CABINET_SAFE_CONTROL_KEYS = [
    *CABINET_SET_DEFAULT_PARAMS.keys(),
]

# ERV-* statusAll field map: the CABINET map minus the CO2 fields (ERV-01 has
# no CO2 sensor) plus ERV-01-specific keys. The extra keys make the runtime
# probe score ERV above CABINET, so entries already pinned to CABINET by
# older versions migrate to ERV on the first poll without being re-added.
ERV_STATUS_ALL_FIELD_MAP = {
    **{
        key: value
        for key, value in CABINET_STATUS_ALL_FIELD_MAP.items()
        if key not in ("raCO2Cur", "raCO2Max")
    },
    "saPM25Cur": "saPMC",
    "autoSensitivity": "autoSensitivity",
    "saFilterClCycle": "saFilterClCycle",
    "saFilterExCycle": "saFilterExCycle",
    "saFilterClTimeLeft": "saFilterClTimeLeft",
    "oaFilterClTimeLeft": "oaFilterClTimeLeft",
    "pm25SensorClTimeLeft": "pm25SensorClTimeLeft",
}

DEFAULT_ERV_PARAMS = {
    "runSta": 0,
    "runM": 255,
    "airVo": 255,
    "holM": 255,
    "windPath": 0,
    "pPressureMode": 255,
    "HeatM": 255,
    "saFilExTL": 255,
    "raFilExTL": 255,
}

# setData from the official 0800/ERV-01 api_utility.js: 255 = keep,
# timer hour/minute 127 = keep. The page always sends this full bean with
# only the target field changed.
ERV_SET_DEFAULT_PARAMS = {
    "runningStatus": 255,
    "runningMode": 255,
    "airVolume": 255,
    "heatingMode": 255,
    "pPressureMode": 255,
    "holidayMode": 255,
    "autoSensitivity": 255,
    "oaFilterExist": 255,
    "saFilterClCycle": 255,
    "oaFilterClCycle": 255,
    "saFilterExCycle": 255,
    "oaFilterExCycle": 255,
    "saFilterExist": 255,
    "onTimerSetting": 255,
    "onTimerHour": 127,
    "onTimerMinute": 127,
    "offTimerSetting": 255,
    "offTimerHour": 127,
    "offTimerMinute": 127,
}

ERV_SET_FIELD_NAME_MAP = {
    "runSta": "runningStatus",
    "runM": "runningMode",
    "airVo": "airVolume",
    "holM": "holidayMode",
    "pPressureMode": "pPressureMode",
    "HeatM": "heatingMode",
}

ERV_SAFE_CONTROL_KEYS = [
    *ERV_SET_DEFAULT_PARAMS.keys(),
]

DEFAULT_DC_ERV_PARAMS = {
    "runSta": 0,
    "runM": 255,
    "airVo": 255,
    "preSet": 255,
    "preM": 255,
    "holM": 255,
    "pmSen": 255,
    "coSen": 255,
    "tvSen": 255,
    "userSupWind": 255,
    "userExhWind": 255,
    "aircJoi": 255,
    "oaFilEx": 255,
}

for _index in range(1, 7):
    DEFAULT_DC_ERV_PARAMS[f"tSta{_index}"] = 255
    DEFAULT_DC_ERV_PARAMS[f"tM{_index}"] = 255
    DEFAULT_DC_ERV_PARAMS[f"tWind{_index}"] = 255
    DEFAULT_DC_ERV_PARAMS[f"tSet{_index}"] = 255
    DEFAULT_DC_ERV_PARAMS[f"tH{_index}"] = 127
    DEFAULT_DC_ERV_PARAMS[f"tMin{_index}"] = 127
    DEFAULT_DC_ERV_PARAMS[f"tWeek{_index}"] = 255

DC_ERV_CONTROL_PARAMS = {
    **DEFAULT_DC_ERV_PARAMS,
    "runSta": 255,
}

SMALL_ERV_SAFE_CONTROL_KEYS = [
    CONF_DEVICE_ID,
    CONF_TOKEN,
    CONF_USR_ID,
    *DEFAULT_SMALL_ERV_PARAMS.keys(),
]

MID_ERV_SAFE_CONTROL_KEYS = [
    CONF_DEVICE_ID,
    CONF_TOKEN,
    CONF_USR_ID,
    *DEFAULT_MID_ERV_PARAMS.keys(),
]

DEHUMID_MID_ERV_SAFE_CONTROL_KEYS = [
    CONF_DEVICE_ID,
    CONF_TOKEN,
    CONF_USR_ID,
    *DEFAULT_DEHUMID_MID_ERV_PARAMS.keys(),
]

DC_ERV_SAFE_CONTROL_KEYS = [
    CONF_DEVICE_ID,
    CONF_TOKEN,
    CONF_USR_ID,
    *DEFAULT_DC_ERV_PARAMS.keys(),
]

MID_ERV_FILTER_SELECTS = (
    {
        "field": "saFilEx",
        "options": {1: "60天", 2: "90天", 3: "120天"},
        "suffix": "sa_filter_ex",
        "name_suffix": "PM2.5滤网更换周期",
        "icon": "mdi:air-filter",
    },
    {
        "field": "raFilEx",
        "options": {
            0: "180天",
            1: "210天",
            2: "240天",
            3: "270天",
            4: "300天",
            5: "330天",
            6: "365天",
        },
        "suffix": "ra_filter_ex",
        "name_suffix": "回风滤网更换周期",
        "icon": "mdi:air-filter",
    },
    {
        "field": "saFilCl",
        "options": {0: "30天", 1: "60天"},
        "suffix": "sa_filter_cl",
        "name_suffix": "PM2.5滤网清洗提醒",
        "icon": "mdi:broom",
    },
    {
        "field": "raFilCl",
        "options": {0: "30天", 1: "60天"},
        "suffix": "ra_filter_cl",
        "name_suffix": "回风滤网清洗提醒",
        "icon": "mdi:broom",
    },
)

DC_ERV_EXTRA_SELECTS = (
    {
        "field": "preSet",
        "options": {0: "标准模式", 1: "正压模式", 2: "自定义模式"},
        "suffix": "pressure_mode",
        "name_suffix": "压差模式",
        "icon": "mdi:gauge",
    },
    {
        "field": "preM",
        "options": {0: "弱", 1: "中", 2: "强"},
        "suffix": "pressure_level",
        "name_suffix": "正压强度",
        "icon": "mdi:gauge-low",
        "available_when": {"field": "preSet", "value": 1},
    },
    {
        "field": "userSupWind",
        "options": {0: "0%", 20: "20%", 40: "40%", 60: "60%", 80: "80%", 100: "100%"},
        "suffix": "supply_wind",
        "name_suffix": "自定义送风量",
        "icon": "mdi:arrow-up-circle-outline",
        "available_when": {"field": "preSet", "value": 2},
    },
    {
        "field": "userExhWind",
        "options": {0: "0%", 20: "20%", 40: "40%", 60: "60%", 80: "80%", 100: "100%"},
        "suffix": "exhaust_wind",
        "name_suffix": "自定义排风量",
        "icon": "mdi:arrow-down-circle-outline",
        "available_when": {"field": "preSet", "value": 2},
    },
    {
        "field": "oaFilEx",
        "options": {0: "90天", 1: "120天", 2: "150天", 3: "180天"},
        "suffix": "oa_filter_cycle",
        "name_suffix": "外滤网更换周期",
        "icon": "mdi:air-filter",
    },
    {
        "field": "pmSen",
        "options": {0: "35 µg/m³", 1: "50 µg/m³", 2: "75 µg/m³"},
        "suffix": "pm25_sensitivity",
        "name_suffix": "PM2.5触发阈值",
        "icon": "mdi:blur",
    },
    {
        "field": "coSen",
        "options": {0: "800 ppm", 1: "1000 ppm", 2: "1500 ppm"},
        "suffix": "co2_sensitivity",
        "name_suffix": "CO2触发阈值",
        "icon": "mdi:molecule-co2",
    },
    {
        "field": "tvSen",
        "options": {0: "低", 1: "高"},
        "suffix": "tvoc_sensitivity",
        "name_suffix": "TVOC触发阈值",
        "icon": "mdi:air-purifier",
    },
)

# LD6C (FV-50ZDP2C, issue #4) control params. Field list from the Panasonic
# App's Ld6cDevStateSetBean (rudyll repo, 2026-08-08): full old-protocol bean,
# 255 = keep, timers use 127. Note saFilEx is lowercase on the wire (matches
# the LD6C GET/statusAll fields; App bean renders it as saFilEX).
DEFAULT_LD6C_PARAMS = {
    "runSta": 255,
    "runM": 255,
    "airVo": 255,
    "winDir": 255,
    "heatM": 255,
    "nanoe": 255,
    "preSet": 255,
    "preM": 255,
    "holM": 255,
    "pmSen": 255,
    "co2Sen": 255,
    "tvSen": 255,
    "saFilCl": 255,
    "oaFilCl": 255,
    "resFilCl": 255,
    "saFilEx": 255,
    "oaFilEx": 255,
    "resFilEx": 255,
    "saFilSet": 255,
    "tSet": 255,
    "slfSendW": 255,
    "slfOutW": 255,
    "airBind": 255,
    "clFilReset": 255,
    "saFilExReset": 255,
    "oaFilExReset": 255,
    "raFilExReset": 255,
    "resFilExReset": 255,
    "dehumid": 255,
    "humidSet": 255,
    "breathLight": 255,
}

for _index in range(1, 7):
    DEFAULT_LD6C_PARAMS[f"tSta{_index}"] = 255
    DEFAULT_LD6C_PARAMS[f"tM{_index}"] = 255
    DEFAULT_LD6C_PARAMS[f"tWind{_index}"] = 255
    DEFAULT_LD6C_PARAMS[f"tSet{_index}"] = 255
    DEFAULT_LD6C_PARAMS[f"tH{_index}"] = 127
    DEFAULT_LD6C_PARAMS[f"tMin{_index}"] = 127
    DEFAULT_LD6C_PARAMS[f"tWeek{_index}"] = 255

for _index in range(1, 11):
    DEFAULT_LD6C_PARAMS[f"res{_index}"] = 255

LD6C_SAFE_CONTROL_KEYS = [
    CONF_DEVICE_ID,
    CONF_TOKEN,
    CONF_USR_ID,
    *DEFAULT_LD6C_PARAMS.keys(),
]

# NEWDCERV control params from the App's NewDevSetBean (rudyll repo): shares
# DCERV's enums but sends its own field set (nanoe/pmFstFilCl/pmFstFilEx/
# returnInFilEx/InLoopFilEx). Timers use the 1-6 loop without tM/tWind.
DEFAULT_NEW_DCERV_PARAMS = {
    "runSta": 255,
    "runM": 255,
    "airVo": 255,
    "preM": 255,
    "holM": 255,
    "autoSen": 255,
    "nanoe": 255,
    "oaPMC": 255,
    "pmFstFilCl": 255,
    "pmFstFilEx": 255,
    "oaFilEx": 255,
    "returnInFilEx": 255,
    "InLoopFilEx": 255,
}

for _index in range(1, 7):
    DEFAULT_NEW_DCERV_PARAMS[f"tSta{_index}"] = 255
    DEFAULT_NEW_DCERV_PARAMS[f"tSet{_index}"] = 255
    DEFAULT_NEW_DCERV_PARAMS[f"tH{_index}"] = 127
    DEFAULT_NEW_DCERV_PARAMS[f"tMin{_index}"] = 127
    DEFAULT_NEW_DCERV_PARAMS[f"tWeek{_index}"] = 255

NEW_DCERV_SAFE_CONTROL_KEYS = [
    CONF_DEVICE_ID,
    CONF_TOKEN,
    CONF_USR_ID,
    *DEFAULT_NEW_DCERV_PARAMS.keys(),
]

LD6C_EXTRA_SELECTS = (
    {
        "field": "preSet",
        "options": {0: "标准模式", 1: "正压模式", 2: "自定义模式"},
        "suffix": "pressure_mode",
        "name_suffix": "压差模式",
        "icon": "mdi:gauge",
    },
    {
        "field": "preM",
        "options": {0: "弱", 1: "中", 2: "强"},
        "suffix": "pressure_level",
        "name_suffix": "正压强度",
        "icon": "mdi:gauge-low",
        "available_when": {"field": "preSet", "value": 1},
    },
    {
        "field": "slfSendW",
        "options": {0: "0%", 20: "20%", 40: "40%", 60: "60%", 80: "80%", 100: "100%"},
        "suffix": "supply_wind",
        "name_suffix": "自定义送风量",
        "icon": "mdi:arrow-up-circle-outline",
        "available_when": {"field": "preSet", "value": 2},
    },
    {
        "field": "slfOutW",
        "options": {0: "0%", 20: "20%", 40: "40%", 60: "60%", 80: "80%", 100: "100%"},
        "suffix": "exhaust_wind",
        "name_suffix": "自定义排风量",
        "icon": "mdi:arrow-down-circle-outline",
        "available_when": {"field": "preSet", "value": 2},
    },
)

# Data-driven protocol detection. Vendor model strings are deliberately NOT
# used (substring model matching misidentified FY-25ZDP1C as MidERV); instead
# each protocol declares the statusAll/status field keys that identify it.
# Checked at config time against device metadata, and at runtime by the
# coordinator probe loop.
PROTOCOL_SIGNATURES = {
    DEVICE_SUBTYPE_CABINET: CABINET_SIGNATURE_KEYS,
    DEVICE_SUBTYPE_LD5C: (
        "runningStatus",
        "runningMode",
        "airVolume",
        "holidayMode",
        "windPath",
    ),
    DEVICE_SUBTYPE_LD6C: LD6C_SIGNATURE_KEYS,
    DEVICE_SUBTYPE_NEW_DC_ERV: NEW_DCERV_SIGNATURE_KEYS,
    DEVICE_SUBTYPE_DC_ERV: DC_ERV_SIGNATURE_KEYS,
    DEVICE_SUBTYPE_MID_ERV_DEHUMID: DEHUMID_MID_ERV_SIGNATURE_KEYS,
    DEVICE_SUBTYPE_MID_ERV: MID_ERV_SIGNATURE_KEYS,
    DEVICE_SUBTYPE_SMALL_ERV: SMALL_ERV_SIGNATURE_KEYS,
}

SUPPORTED_ERV_SUBTYPES = {
    # CABINET-* first so runtime probe scores it against its own statusAll
    # signature before LD5C can claim overlapping long camelCase fields.
    DEVICE_SUBTYPE_CABINET: {
        "label": "CabinetERV",
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusMidERV",
        # SET verified live (jimmy-tsui fork): only InfoERV and
        # InfoFloorPlacedERV return HTTP 200 + todoId. FloorPlacedERV is
        # the semantic match for the cabinet family (FY-50ZR1C / 70ZR1C).
        # MidERV short names are silently dropped - same LD5C v1.7.3 lesson.
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusInfoFloorPlacedERV",
        "default_params": DEFAULT_CABINET_PARAMS,
        "control_params": CABINET_SET_DEFAULT_PARAMS,
        "set_field_name_map": CABINET_SET_FIELD_NAME_MAP,
        "set_identity_top_level": True,
        "set_request_id": 2,
        "use_xtoken_header": True,
        # Both the full 23-field bean and this Referer are required. A short
        # bean or a missing Referer is queued as todoId and silently dropped
        # by the cloud (issue #10, HAR-confirmed).
        "referer_template": CABINET_REFERER_TEMPLATE,
        "merge_current_status_for_control": False,
        "single_field_commands": True,
        "safe_control_keys": CABINET_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": CABINET_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": CABINET_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": CABINET_AIR_VOLUME_STEPS,
        "run_mode_to_option": CABINET_RUN_MODE_TO_OPTION,
        "option_to_run_mode": CABINET_OPTION_TO_RUN_MODE,
        "run_mode_linked_changes": CABINET_RUN_MODE_LINKED_CHANGES,
        "signature_keys": CABINET_SIGNATURE_KEYS,
        "extra_selects": (),
        "uses_status_all": True,
        "status_all_field_map": CABINET_STATUS_ALL_FIELD_MAP,
    },
    DEVICE_SUBTYPE_ERV: {
        "label": "InfoERV",
        # Sensors from the live MidERV GET (verified on FV-09ZVDH1C); control
        # state from statusAll, same as CABINET.
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusMidERV",
        # Official 0800/ERV-01 web control page (api_utility.js).
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusInfoERV",
        "default_params": DEFAULT_ERV_PARAMS,
        "control_params": ERV_SET_DEFAULT_PARAMS,
        "set_field_name_map": ERV_SET_FIELD_NAME_MAP,
        "set_identity_top_level": True,
        "set_request_id": 2,
        "use_xtoken_header": True,
        "merge_current_status_for_control": False,
        "single_field_commands": True,
        "safe_control_keys": ERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": CABINET_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": CABINET_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": ERV_AIR_VOLUME_STEPS,
        "run_mode_to_option": ERV_RUN_MODE_TO_OPTION,
        "option_to_run_mode": ERV_OPTION_TO_RUN_MODE,
        "run_mode_linked_changes": ERV_RUN_MODE_LINKED_CHANGES,
        # Sleep locks the lowest air volume. Setting a speed while asleep
        # leaves sleep for the pre-sleep mode (heat exchange if unknown).
        "sleep_run_mode": 3,
        "sleep_exit_default_run_mode": 0,
        "signature_keys": frozenset(ERV_STATUS_ALL_FIELD_MAP),
        "extra_selects": (),
        "uses_status_all": True,
        "status_all_field_map": ERV_STATUS_ALL_FIELD_MAP,
        # Only probe this protocol for devices whose cloud devSubTypeId says
        # ERV: its statusAll fields overlap CABINET, and a score-based switch
        # must never move a real cabinet unit onto the ERV SET endpoint.
        "dev_sub_type_prefixes": ("ERV",),
    },
    DEVICE_SUBTYPE_SMALL_ERV: {
        "label": "SmallERV",
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusSmallERV",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusSmallERV",
        "default_params": DEFAULT_SMALL_ERV_PARAMS,
        "control_params": DEFAULT_SMALL_ERV_PARAMS,
        "merge_current_status_for_control": True,
        "single_field_commands": False,
        "safe_control_keys": SMALL_ERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": SMALL_ERV_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": SMALL_ERV_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": SMALL_ERV_AIR_VOLUME_STEPS,
        "signature_keys": SMALL_ERV_SIGNATURE_KEYS,
        "extra_selects": (),
    },
    DEVICE_SUBTYPE_MID_ERV: {
        "label": "MidERV",
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusMidERV",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusMidERV",
        "default_params": DEFAULT_MID_ERV_PARAMS,
        "control_params": MID_ERV_CONTROL_PARAMS,
        "merge_current_status_for_control": False,
        "single_field_commands": True,
        "safe_control_keys": MID_ERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": MID_ERV_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": MID_ERV_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": MID_ERV_AIR_VOLUME_STEPS,
        "run_mode_to_option": MID_ERV_RUN_MODE_TO_OPTION,
        "option_to_run_mode": MID_ERV_OPTION_TO_RUN_MODE,
        "signature_keys": MID_ERV_SIGNATURE_KEYS,
        "extra_selects": MID_ERV_FILTER_SELECTS,
    },
    DEVICE_SUBTYPE_MID_ERV_DEHUMID: {
        "label": "MidERV Dehumid",
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusMidERV",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusMidERV",
        "default_params": DEFAULT_DEHUMID_MID_ERV_PARAMS,
        "control_params": DEFAULT_DEHUMID_MID_ERV_PARAMS,
        "merge_current_status_for_control": False,
        "single_field_commands": False,
        "safe_control_keys": DEHUMID_MID_ERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": {},
        "air_volume_to_preset": {},
        "air_volume_steps": [],
        "run_mode_to_option": DEHUMID_MID_ERV_RUN_MODE_TO_OPTION,
        "option_to_run_mode": DEHUMID_MID_ERV_OPTION_TO_RUN_MODE,
        "signature_keys": DEHUMID_MID_ERV_SIGNATURE_KEYS,
        "extra_selects": (),
    },
    DEVICE_SUBTYPE_SMALL_ERV_SEC: {
        "label": "SmallERV-Sec (FV-25ZM2C)",
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusDCERV",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusDCERV",
        "default_params": DEFAULT_DC_ERV_PARAMS,
        "control_params": DC_ERV_CONTROL_PARAMS,
        "merge_current_status_for_control": True,
        "single_field_commands": False,
        "safe_control_keys": DC_ERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": SMALL_ERV_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": SMALL_ERV_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": SMALL_ERV_AIR_VOLUME_STEPS,
        # No run modes on this unit (always heat exchange); the DCERV
        # thresholds / custom supply-exhaust selects are not exposed.
        "run_mode_to_option": {},
        "option_to_run_mode": {},
        "signature_keys": frozenset(),
        "extra_selects": (),
        "status_request_id": 1,
        "status_ui_version": 4.0,
        "set_request_id": 1,
        # Only for devices whose cloud devSubTypeId is smallErvSec, and for
        # those it is the only protocol probed (see erv._pinned_subtype).
        "dev_sub_type_prefixes": ("SMALLERVSEC",),
        "pin_by_dev_sub_type": True,
    },
    DEVICE_SUBTYPE_DC_ERV: {
        "label": "DCERV-03",
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusDCERV",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusDCERV",
        "default_params": DEFAULT_DC_ERV_PARAMS,
        "control_params": DC_ERV_CONTROL_PARAMS,
        "merge_current_status_for_control": True,
        "single_field_commands": False,
        "safe_control_keys": DC_ERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": DC_ERV_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": DC_ERV_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": DC_ERV_AIR_VOLUME_STEPS,
        "run_mode_to_option": DC_ERV_RUN_MODE_TO_OPTION,
        "option_to_run_mode": DC_ERV_OPTION_TO_RUN_MODE,
        "signature_keys": DC_ERV_SIGNATURE_KEYS,
        "extra_selects": DC_ERV_EXTRA_SELECTS,
        "status_request_id": 1,
        "status_ui_version": 4.0,
        "set_request_id": 1,
    },
    DEVICE_SUBTYPE_LD5C: {
        "label": "LD5C",
        # GET and SET both use the dedicated Info-family endpoints. The live
        # Info GET returns the device's own long camelCase fields (control
        # state + sensors), mapped to internal names via status_all_field_map.
        # The device-list statusAll cache is NOT used for reads - it does not
        # refresh after cloud control commands, which made the UI fall back to
        # stale OFF/unknown states (issue #1, v1.7.4).
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusInfoLD5C",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusInfoLD5C",
        "default_params": DEFAULT_LD5C_PARAMS,
        "control_params": LD5C_SET_DEFAULT_PARAMS,
        "merge_current_status_for_control": False,
        "single_field_commands": True,
        "safe_control_keys": LD5C_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": MID_ERV_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": MID_ERV_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": MID_ERV_AIR_VOLUME_STEPS,
        "run_mode_to_option": LD5C_RUN_MODE_TO_OPTION,
        "option_to_run_mode": LD5C_OPTION_TO_RUN_MODE,
        "signature_keys": LD5C_SIGNATURE_KEYS,
        "extra_selects": (),
        "status_request_id": 2,
        "set_request_id": 0,
        "uses_status_all": False,
        "status_all_field_map": LD5C_STATUS_ALL_FIELD_MAP,
        "status_identity_top_level": True,
        # The live Info GET returns real-time control state but its sensor
        # fields are invalid sentinels on LD5C; real sensor readings come from
        # the MidERV GET endpoint (v1.7.5, issue #1).
        "aux_get_url": "https://app.psmartcloud.com/App/ADevGetStatusMidERV",
        "aux_sensor_keys": (
            "oaPMC",
            "oaHumC",
            "oaTeC",
            "raFilExTL",
        ),
        "set_field_name_map": LD5C_SET_FIELD_NAME_MAP,
        "set_identity_top_level": True,
        "use_xtoken_header": True,
        "supports_holiday_switch": False,
    },
    DEVICE_SUBTYPE_LD6C: {
        "label": "LD6C",
        # LD6C (FV-50ZDP2C, issue #4) is an old-protocol ERV like DCERV: its
        # own short-name GET endpoint (ADevGetStatusLD6C, 134 fields) returns
        # real control + sensor values, and SET uses ADevSetStatusLD6C with
        # the DCERV-style full bean (merge current status, 255 = keep).
        # Endpoint liveness verified 2026-08-08: no Info-family variants exist
        # (ADevSetStatusInfoLD6C/ADevGetStatusInfoLD6C both 404) and no web
        # control page (0800/LD6C 404) - old-protocol confirmed.
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusLD6C",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusLD6C",
        "default_params": DEFAULT_LD6C_PARAMS,
        "control_params": DEFAULT_LD6C_PARAMS,
        "merge_current_status_for_control": True,
        "single_field_commands": False,
        "safe_control_keys": LD6C_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": LD6C_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": LD6C_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": LD6C_AIR_VOLUME_STEPS,
        # LD6C run-mode enum from Panasonic App's Ld6cBeanConvert (rudyll
        # repo): 1=热交换, 4=内循环, 6=自动ECO, 7=消毒. Air volume: 0=静音,
        # 1=低, 2=高 (v1.7.7 corrected the v1.7.6 DCERV-style [0,1] guess).
        "run_mode_to_option": LD6C_RUN_MODE_TO_OPTION,
        "option_to_run_mode": LD6C_OPTION_TO_RUN_MODE,
        "signature_keys": LD6C_SIGNATURE_KEYS,
        "extra_selects": LD6C_EXTRA_SELECTS,
        "status_request_id": 1,
        "status_ui_version": 4.0,
        "set_request_id": 1,
    },
    DEVICE_SUBTYPE_NEW_DC_ERV: {
        "label": "NEWDCERV",
        # NewDCERV (App NewDevSetBean family): shares DCERV run-mode/air-volume
        # enums and old-protocol shape, own GET/SET endpoints
        # (ADevGetStatusNewDCERV / ADevSetStatusNewDCERV, both verified alive
        # 2026-08-08) and its own SET bean fields. No web control page (0800
        # family 404) - old-protocol confirmed.
        "get_url": "https://app.psmartcloud.com/App/ADevGetStatusNewDCERV",
        "set_url": "https://app.psmartcloud.com/App/ADevSetStatusNewDCERV",
        "default_params": DEFAULT_NEW_DCERV_PARAMS,
        "control_params": DEFAULT_NEW_DCERV_PARAMS,
        "merge_current_status_for_control": True,
        "single_field_commands": False,
        "safe_control_keys": NEW_DCERV_SAFE_CONTROL_KEYS,
        "preset_to_air_volume": DC_ERV_PRESET_TO_AIR_VOLUME,
        "air_volume_to_preset": DC_ERV_AIR_VOLUME_TO_PRESET,
        "air_volume_steps": DC_ERV_AIR_VOLUME_STEPS,
        "run_mode_to_option": DC_ERV_RUN_MODE_TO_OPTION,
        "option_to_run_mode": DC_ERV_OPTION_TO_RUN_MODE,
        "signature_keys": NEW_DCERV_SIGNATURE_KEYS,
        "extra_selects": (),
        "status_request_id": 1,
        "status_ui_version": 4.0,
        "set_request_id": 1,
    },
}

SUPPORTED_ERV_CATEGORIES = {
    ERV_DEVICE_CATEGORY,
    ERV_DEVICE_CATEGORY_ALT,
}

SUPPORTED_ERV_DEVICE_HINTS = {
    DEVICE_SUBTYPE_SMALL_ERV,
    DEVICE_SUBTYPE_SMALL_ERV_SEC,
    DEVICE_SUBTYPE_MID_ERV,
    DEVICE_SUBTYPE_MID_ERV_DEHUMID,
    DEVICE_SUBTYPE_DC_ERV,
    DEVICE_SUBTYPE_NEW_DC_ERV,
    DEVICE_SUBTYPE_LD5C,
    DEVICE_SUBTYPE_LD6C,
    DEVICE_SUBTYPE_CABINET,
    DEVICE_SUBTYPE_ERV,
}
