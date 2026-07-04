---
name: house-search
description: 房源搜索助手，支持租房和买房。根据工作地点，用高德地图查找周边地铁站或步行/骑行范围，在贝壳找房抓取符合条件的房源并按片区整理输出。触发场景：用户说"帮我找房""搜租房""找二手房"或提到想搜索某地附近的房源。
---

# House Search 找房助手

## 前置检查

运行前检查 `AMAP_KEY` 环境变量是否存在：

```bash
echo $AMAP_KEY
```

若为空，提示用户：
> 需要先配置高德 API Key：在终端运行 `export AMAP_KEY=你的Key`，或加到 `~/.zshrc` / `~/.bashrc` 中永久生效。高德 API Key 可在 [lbs.amap.com](https://lbs.amap.com) 免费注册获取。

---

## 第一步：向用户确认需求

一次性询问以下信息（合并成一条消息）：

1. **工作/目标地点**：完整地址或地铁站名（如"深圳光启未来中心"）
2. **租房还是买房**：整租 / 合租 / 二手房
3. **预算上限**：元/月（租房）或 万元（买房）
4. **通勤方式**（三选一）：
   - 地铁 N 站以内（含换乘）
   - 步行 N 公里以内
   - 骑行 N 公里以内
5. **城市**（默认深圳）

收到回答后，**复述确认一次**，用户确认后再继续。

---

## 第二步：用高德 API 找目标地铁站

运行以下脚本，找到满足通勤条件的地铁站列表：

```bash
python3 ~/.claude/skills/house-search/scripts/amap.py \
  --address "用户输入的地址" \
  --mode "metro|walk|bike" \
  --distance N \
  --city "深圳"
```

脚本输出 JSON 格式的站点列表，例如：
```json
[
  {"name": "深大", "distance_m": 800, "stops": 0},
  {"name": "高新园", "distance_m": 1200, "stops": 1},
  {"name": "桃园", "distance_m": 2100, "stops": 2}
]
```

将站点列表展示给用户，询问是否有需要删除或添加的站点，确认后继续。

---

## 第三步：获取贝壳 Cookie（仅租房）

买房模式跳过此步。

提示用户：
> 需要从浏览器复制登录 Cookie 才能抓取贝壳数据（每次大约有效 30 分钟）。
> 步骤：
> 1. 打开 [sz.zu.ke.com/zufang](https://sz.zu.ke.com/zufang)，确保已登录
> 2. 按 F12 → Network 标签 → 点击任意一个请求
> 3. 在 Request Headers 里找到 `Cookie:` 那一行
> 4. 完整复制 Cookie 字符串粘贴回来

---

## 第四步：运行贝壳爬虫

```bash
python3 ~/.claude/skills/house-search/scripts/beike.py \
  --stations "深大,高新园,桃园" \
  --budget 5000 \
  --mode rent \
  --city sz \
  --cookie "用户粘贴的Cookie字符串"
```

买房模式（mode=buy）不需要 cookie 参数，直接运行。

脚本输出结果到 `/tmp/house_search_results.json`，同时打印抓取进度。

---

## 第五步：读取并整理结果

```python
import json

with open('/tmp/house_search_results.json', encoding='utf-8') as f:
    results = json.load(f)
```

按以下方式整理输出：

1. **去重**：按房源链接去重
2. **过滤**：剔除明显偏远区域（如龙岗、坪山、盐田、宝安 — 除非用户目标地在这些区）
3. **分组**：按贝壳标注的行政区 + 子区域（如"南山区 - 南头"）分组
4. **排序**：每组内按价格升序

输出格式：

```
## 南头片区（12号线中山公园站 / 1号线桃园站）

| 价格 | 小区 | 户型 | 面积 | 链接 |
|------|------|------|------|------|
| 3000 | 中兴之家 | 1室1厅 | 35㎡ | [查看](链接) |
...

## 后海片区（2号线后海站 / 12号线南油站）
...
```

最后输出总计条数，以及结果已保存到 `/tmp/house_search_results.json`。

---

## 注意事项

- 贝壳 Cookie 约 30 分钟过期，若抓取时出现验证码提示，需重新获取
- 高德 API 默认使用环境变量 `AMAP_KEY`，不要在对话中明文显示 Key
- 代理：脚本默认尝试 `127.0.0.1:7897`（Clash），没有代理也能正常运行（直连高德 API）
- 买房模式抓取二手房，URL 格式不同（ke.com/ershoufang/），Cookie 同样需要登录态
