"""
地铁站名 → 贝壳找房 URL slug 映射表
覆盖深圳全线路主要站点，其他城市可扩展

站名不含「站」字，如「深大」而非「深大站」
"""

# 深圳地铁站 slug 映射
# 来源：贝壳 sz.zu.ke.com 实测 URL 关键词
_SHENZHEN = {
    # 1号线（罗宝线）
    "罗湖": "luohu",
    "国贸": "guomao",
    "老街": "laojie",
    "大剧院": "dajuyuan",
    "科学馆": "kexueguan",
    "华强路": "huaqianglu",
    "岗厦": "gangxia",
    "购物公园": "gouwugongyuan",
    "香蜜湖": "xiangmihu",
    "车公庙": "chegongmiao",
    "竹子林": "zhuzilinn",
    "侨城东": "qiaochengdong",
    "华侨城": "huaqiaocheng",
    "世界之窗": "shijiezhichuang",
    "白石洲": "baishizhou",
    "高新园": "gaoxinyuan",
    "深大": "shenda",
    "桃园": "taoyuan",
    "大新": "daxin",
    "鲤鱼门": "liyumen",
    "前海湾": "qianhaiwan",
    "鲤鱼门": "liyumen",
    "新安": "xinan",
    "西乡": "xixiang",
    "固戍": "gushu",
    "坪洲": "pingzhou",
    "西丽湖": "xilihu",
    "西丽": "xili",
    "兴东": "xingdong",
    "坑梓": "kengzi",

    # 2号线（蛇口线）
    "赤湾": "chiwan",
    "蛇口港": "shekougang",
    "水湾": "shuiwan",
    "海上世界": "haishangshijie",
    "太子湾": "taizwan",
    "东角头": "dongjiaotou",
    "湾厦": "wanxia",
    "海月": "haiyue",
    "登良": "dengliang",
    "后海": "houhai",
    "科苑": "keyuan",
    "深大南": "shendanan",
    "安托山": "antuoshan",
    "侨城北": "qiaochengbei",
    "世界之窗": "shijiezhichuang",
    "深康": "shenkang",
    "景田": "jingtian",
    "莲花西": "lianhuaxi",
    "福田": "futian",
    "市民中心": "shimingzhongxin",
    "少年宫": "shaoniangong",
    "莲花村": "lianhuacun",
    "华强北": "huaqiangbei",
    "燕南": "yannan",
    "黄贝岭": "huangbeiling",
    "新秀": "xinxiu",

    # 4号线（龙华线）
    "福田口岸": "futiankou",
    "福民": "fumin",
    "会展中心": "huizhanzhongxin",
    "市民中心": "shimingzhongxin",
    "莲花北": "lianhuabei",
    "上梅林": "shangmeilin",
    "民乐": "minle",
    "白石龙": "baishilong",
    "深圳北": "shenzhenBei",
    "红山": "hongshan",
    "上塘": "shangtang",
    "龙胜": "longsheng",
    "龙华": "longhua",
    "清湖": "qinghu",
    "清湖北": "qinghubei",

    # 5号线（环中线）
    "赤湾": "chiwan",
    "前湾": "qianwan",
    "荔湾": "liwan",
    "兴华": "xinghua",
    "宝安中心": "baoanzhongxin",
    "翻身": "fanshen",
    "灵芝": "lingzhi",
    "凤凰": "fenghuang",
    "坂田": "bantian",
    "五和": "wuhe",
    "布芳": "bufang",
    "杨美": "yangmei",
    "上水径": "shangshuijing",
    "布吉": "buji",
    "长龙": "changlong",
    "黄贝岭": "huangbeiling",

    # 7号线
    "西丽": "xili",
    "深云": "shenyun",
    "龙井": "longjing",
    "西丽湖": "xilihu",
    "茶光": "chaguang",
    "珠光": "zhuguang",
    "高新南": "gaoxinnan",
    "高新中": "gaoxinzhong",
    "高新北": "gaoxinbei",
    "深大北": "shendabei",
    "安托山": "antuoshan",
    "农林": "nonglin",
    "上沙": "shangsha",
    "沙尾": "shawei",
    "石厦": "shixia",
    "福民": "fumin",
    "皇岗口岸": "huanggangkou",
    "赤尾": "chiwei",
    "益田": "yitian",
    "八卦岭": "bagualing",
    "笋岗": "sungen",
    "华强北": "huaqiangbei",
    "田贝": "tianbei",
    "水贝": "shuibei",

    # 9号线（梅林线）
    "前湾": "qianwan",
    "梦海": "menghai",
    "南油": "nanyou",
    "中山公园": "zhongsangongyuan",
    "侨城北": "qiaochengbei",
    "香梅北": "xiangmeibei",
    "梅景": "meijing",
    "下梅林": "xiameilin",
    "梅村": "meicun",
    "孖岭": "maling",
    "五和": "wuhe",
    "木棉湾": "mumianwan",
    "坂田北": "bantian",
    "雪象": "xuexiang",
    "平湖": "pinghu",

    # 11号线（机场线）
    "福田": "futian",
    "车公庙": "chegongmiao",
    "红树湾南": "hongshuwan",
    "后海": "houhai",
    "南山": "nanshan",
    "前海湾": "qianhaiwan",
    "宝安": "baoan",
    "机场": "jichang",

    # 12号线
    "桃园": "taoyuan",
    "中山公园": "zhongshangongyuan",
    "南油": "nanyou",
    "前海": "qianhai",
    "兴华": "xinghua",
    "立新": "lixin",
    "新桥东": "xinqiaodong",
    "松岗": "songgang",

    # 人才公园 / 其他
    "人才公园": "rencaigongyuan",
    "红树湾": "hongshuwan",
}

# 其他城市可在这里扩展
_BEIJING = {}
_SHANGHAI = {}

_CITY_MAP = {
    "sz": _SHENZHEN,
    "shenzhen": _SHENZHEN,
    "深圳": _SHENZHEN,
    "bj": _BEIJING,
    "beijing": _BEIJING,
    "北京": _BEIJING,
    "sh": _SHANGHAI,
    "shanghai": _SHANGHAI,
    "上海": _SHANGHAI,
}


def get_slug(station_name: str, city: str = "sz") -> str:
    """
    根据站名获取贝壳 URL slug。
    找不到时返回空字符串。
    """
    mapping = _CITY_MAP.get(city, _SHENZHEN)
    # 去掉「站」字
    name = station_name.replace("站", "").strip()
    return mapping.get(name, "")


def list_all(city: str = "sz"):
    mapping = _CITY_MAP.get(city, _SHENZHEN)
    return dict(mapping)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            slug = get_slug(name)
            print(f"{name} → {slug if slug else '（未收录）'}")
    else:
        print(f"深圳共收录 {len(_SHENZHEN)} 个站点")
        for k, v in list(_SHENZHEN.items())[:10]:
            print(f"  {k} → {v}")
        print("  ...")
