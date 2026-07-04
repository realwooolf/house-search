# house-search

找房助手 Claude Code Skill — 支持租房和买房，根据工作地点自动搜索贝壳找房周边房源。

## 安装

```bash
npx skills add realwooolf/house-search
```

## 使用

在 Claude Code 里输入 `/house-search`，然后按提示操作。

## 前置配置

### 1. 高德地图 API Key（必须）

前往 [lbs.amap.com](https://lbs.amap.com) 注册，创建应用后获取 Web 服务 Key。

```bash
# 加到 ~/.zshrc 或 ~/.bashrc 中永久生效
export AMAP_KEY=你的Key
```

### 2. Python 依赖

```bash
pip install requests beautifulsoup4
```

### 3. 代理（可选）

脚本自动检测 `127.0.0.1:7897`（Clash 默认端口），有代理自动启用，无代理直连。

## 功能

- **工作地点任意输入**：支持地址或地铁站名
- **通勤方式**：
  - 地铁 N 站（含换乘）
  - 步行 N 公里
  - 骑行 N 公里
- **房源类型**：整租 / 二手房
- **结果去重 + 分组**：按片区展示，附地铁距离和链接

## 注意

- 贝壳找房需要登录 Cookie（约 30 分钟有效），skill 会在运行时提示复制
- 高德 API 每日免费额度足够个人使用
