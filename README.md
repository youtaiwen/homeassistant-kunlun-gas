# 昆仑燃气 Home Assistant 集成与 Python 客户端

一个面向中国石油昆仑燃气的轻量异步 Python 客户端，同时提供 Home Assistant 自定义集成。

## 当前支持范围

- 已验证地区：**甘肃省 · 甘肃昆仑燃气**（`mdmCode=9AX2`）。
- 使用昆仑慧享+ H5 的户号快捷查询接口获取表计及账务数据。
- 查询地址：`https://bol.grs.petrochina.com.cn/api/v1/open/recharge/getUserDebtByUserCode`。
- 不需要微信登录、授权链接、Cookie 或用户令牌。
- 目前只验证了甘肃分公司。其他地区的公司编号和接口行为尚未核实。

这是对现有服务接口的非官方客户端，接口可能随时调整。请遵守服务提供方的使用规则，并自行判断是否适合长期运行。

## 独立 Python 客户端

需要 Python 3.10 或更新版本。可以直接从 GitHub 安装：

```bash
pip install "git+https://github.com/youtaiwen/homeassistant-kunlun-gas.git"
```

异步调用示例：

```python
import asyncio

from kunlun_gas import KunlunGasClient


async def main():
    async with KunlunGasClient() as client:
        reading = await client.fetch_balance("YOUR_GAS_ACCOUNT", region="gansu")
        print(reading)


asyncio.run(main())
```

也可以使用一次性函数：

```python
from kunlun_gas import async_fetch_balance

reading = await async_fetch_balance("YOUR_GAS_ACCOUNT")
```

`fetch_balance` 返回字典，只包含表计和账务字段，例如 `gasVolume`、`gasFee`、`readingLastTime`、`remoteMeterBalance`、`endBalance` 和 `oweAmount`。接口响应中的户主姓名、手机号、地址等字段会被过滤掉。

常见异常为 `InvalidAccountError`（户号或地区不匹配）和 `ServiceError`（网络或服务端异常）。户号会直接发送给中国石油燃气服务接口；客户端本身不会持久化户号或返回数据。

## Home Assistant 安装

### 通过 HACS 添加

1. 在 HACS 的“集成”页面打开右上角菜单，选择“自定义存储库”。
2. 添加 `https://github.com/youtaiwen/homeassistant-kunlun-gas`，类别选择“集成”。
3. 安装 **Kunlun Gas**，然后重启 Home Assistant。
4. 在“设置 → 设备与服务 → 添加集成”中搜索“昆仑燃气”，填写名称和燃气户号。

### 手动安装

把仓库中的 `custom_components/kunlun_gas` 文件夹复制到 Home Assistant 配置目录的 `custom_components/kunlun_gas`，重启 Home Assistant 后再添加集成。

集成每 6 小时查询一次，并创建原始单位传感器，展示接口提供的表端余额、账户余额、欠费、用量、费用和抄表时间等字段。Home Assistant 会按其常规方式保存配置和历史记录。

## 隐私与安全

- 不需要粘贴含 `code` 参数的微信授权链接，不要把此类链接发到公开渠道。
- 查询户号会发送到 `bol.grs.petrochina.com.cn`。
- 代码只保留白名单中的表计和账务字段，不记录户主姓名、手机号或地址。
- 添加集成时，Home Assistant 会在本机配置存储中保存你输入的户号。

## English

This repository contains an async Python client and a Home Assistant custom integration for the verified Gansu Kunlun Gas quick-query endpoint. It currently supports only **Gansu Kunlun Gas (`mdmCode=9AX2`)**. No WeChat login, authorization URL, cookie, or user token is required. The client filters identity and contact fields from the upstream response. See the Chinese sections above for installation and usage details.

## License

MIT. The service endpoint is operated by PetroChina; this project is unofficial and is not affiliated with PetroChina.
