# AsyncRAT C# - 文档索引

欢迎来到 AsyncRAT C# 项目的完整文档中心。本索引将引导您找到所需的所有文档资源。

## 📚 文档导航

### 1. [完整 API 文档](API_DOCUMENTATION.md)
**适合：开发者、高级用户**

详细的 API 参考文档，包含所有公共类、方法、属性的完整说明。

**内容包括：**
- MessagePack 序列化库完整 API
- 客户端核心组件（Settings, ClientSocket, Packet）
- 服务器核心组件（Settings, XmrSettings）
- 加密算法（AES-256, SHA-256）
- 插件系统架构和接口
- 辅助工具类
- 完整使用示例
- 错误处理和最佳实践
- 性能优化建议
- 安全注意事项

📖 [查看完整 API 文档 →](API_DOCUMENTATION.md)

---

### 2. [快速入门指南](QUICK_START_GUIDE.md)
**适合：初学者、新用户**

帮助您快速开始使用 AsyncRAT 的分步指南。

**内容包括：**
- 环境要求
- 项目结构说明
- 编译和配置说明
- 基础示例代码
- 常见任务教程
  - 发送文件
  - 实现心跳检测
  - 创建简单插件
  - 数据压缩
  - 线程安全操作
- 调试技巧
- 性能优化建议
- 故障排除清单

📖 [查看快速入门指南 →](QUICK_START_GUIDE.md)

---

### 3. [实用代码示例](EXAMPLES.md)
**适合：所有用户**

丰富的实用代码示例，可直接用于您的项目。

**内容包括：**

#### 基础通信
- Ping-Pong 实现
- 发送和接收文本消息
- 发送结构化数据

#### 文件传输
- 分块传输大文件
- 文件哈希验证
- 进度显示

#### 加密安全
- 端到端加密通信
- 加密文件传输
- HMAC 验证

#### 插件开发
- 系统信息收集插件
- 屏幕截图插件
- 自定义插件模板

#### 高级应用
- 实时性能监控
- 命令队列系统
- 数据缓存系统
- 完整客户端应用示例

📖 [查看代码示例集合 →](EXAMPLES.md)

---

## 🎯 根据需求选择文档

### 我想...

#### 快速开始使用 AsyncRAT
👉 从 [快速入门指南](QUICK_START_GUIDE.md) 开始

#### 查找特定 API 的用法
👉 查阅 [完整 API 文档](API_DOCUMENTATION.md)

#### 实现特定功能
👉 浏览 [实用代码示例](EXAMPLES.md)

#### 开发自定义插件
👉 阅读 [快速入门指南 - 创建简单插件](QUICK_START_GUIDE.md#任务-3-创建简单插件) 和 [插件开发示例](EXAMPLES.md#插件开发示例)

#### 解决问题或错误
👉 查看 [API 文档 - 故障排除](API_DOCUMENTATION.md#故障排除) 和 [快速入门 - 故障排除清单](QUICK_START_GUIDE.md#故障排除清单)

---

## 📋 核心概念速查

### MessagePack 序列化

MessagePack 是 AsyncRAT 的核心数据格式。

**快速示例：**
```csharp
// 创建和编码
MsgPack msgpack = new MsgPack();
msgpack.ForcePathObject("Packet").AsString = "ping";
byte[] encoded = msgpack.Encode2Bytes();

// 解码
MsgPack received = new MsgPack();
received.DecodeFromBytes(encoded);
string packetType = received.ForcePathObject("Packet").AsString;
```

📖 [完整 MessagePack 文档](API_DOCUMENTATION.md#messagepack-库)

---

### 客户端连接

**快速示例：**
```csharp
// 初始化设置
Settings.InitializeSettings();

// 连接到服务器
ClientSocket.InitializeClient();

// 发送数据
MsgPack msgpack = new MsgPack();
msgpack.ForcePathObject("Packet").AsString = "Message";
ClientSocket.Send(msgpack.Encode2Bytes());
```

📖 [ClientSocket 完整文档](API_DOCUMENTATION.md#clientsocket-类)

---

### 加密通信

**快速示例：**
```csharp
// 初始化加密
Aes256 aes = new Aes256("MySecretKey");

// 加密数据
string encrypted = aes.Encrypt("Confidential Data");

// 解密数据
string decrypted = aes.Decrypt(encrypted);
```

📖 [AES-256 完整文档](API_DOCUMENTATION.md#aes256-类)

---

### 插件系统

**快速示例：**
```csharp
namespace Plugin
{
    public class Plugin
    {
        public void Run(Socket socket, X509Certificate2 cert, 
                       string hwid, byte[] msgpackBytes, ...)
        {
            // 插件实现
        }
    }
}
```

📖 [插件系统完整文档](API_DOCUMENTATION.md#插件系统)

---

## 🔍 常见问题快速链接

### 如何发送文件？
- [快速入门 - 任务 1](QUICK_START_GUIDE.md#任务-1-发送文件)
- [示例 - 分块传输大文件](EXAMPLES.md#示例-4-分块传输大文件)

### 如何加密数据？
- [API 文档 - AES-256 类](API_DOCUMENTATION.md#aes256-类)
- [示例 - 端到端加密通信](EXAMPLES.md#示例-5-端到端加密通信)

### 如何创建插件？
- [快速入门 - 任务 3](QUICK_START_GUIDE.md#任务-3-创建简单插件)
- [示例 - 系统信息收集插件](EXAMPLES.md#示例-6-系统信息收集插件)

### 连接失败怎么办？
- [API 文档 - 故障排除](API_DOCUMENTATION.md#故障排除)
- [快速入门 - 故障排除清单](QUICK_START_GUIDE.md#故障排除清单)

### 如何优化性能？
- [API 文档 - 性能优化建议](API_DOCUMENTATION.md#性能优化建议)
- [快速入门 - 性能优化](QUICK_START_GUIDE.md#性能优化建议)

---

## 📖 推荐学习路径

### 初学者路径

1. ✅ 阅读 [环境要求](QUICK_START_GUIDE.md#环境要求)
2. ✅ 了解 [项目结构](QUICK_START_GUIDE.md#项目结构)
3. ✅ 跟随 [快速开始](QUICK_START_GUIDE.md#快速开始)
4. ✅ 尝试 [基础示例](QUICK_START_GUIDE.md#基础示例)
5. ✅ 浏览 [基础通信示例](EXAMPLES.md#基础通信示例)
6. ✅ 查阅 [MessagePack API](API_DOCUMENTATION.md#messagepack-库)

### 中级开发者路径

1. ✅ 掌握 [ClientSocket API](API_DOCUMENTATION.md#clientsocket-类)
2. ✅ 学习 [加密算法](API_DOCUMENTATION.md#加密算法)
3. ✅ 实现 [文件传输](EXAMPLES.md#文件传输示例)
4. ✅ 了解 [插件系统](API_DOCUMENTATION.md#插件系统)
5. ✅ 尝试 [常见任务](QUICK_START_GUIDE.md#常见任务)

### 高级开发者路径

1. ✅ 深入研究 [完整 API 文档](API_DOCUMENTATION.md)
2. ✅ 开发 [自定义插件](EXAMPLES.md#插件开发示例)
3. ✅ 实现 [高级应用](EXAMPLES.md#高级应用示例)
4. ✅ 优化 [性能和安全](API_DOCUMENTATION.md#性能优化建议)
5. ✅ 贡献代码和文档

---

## 🛠️ API 快速参考

### 核心类

| 类名 | 用途 | 文档链接 |
|------|------|----------|
| `MsgPack` | 数据序列化 | [文档](API_DOCUMENTATION.md#msgpack-类) |
| `ClientSocket` | 网络通信 | [文档](API_DOCUMENTATION.md#clientsocket-类) |
| `Aes256` | 数据加密 | [文档](API_DOCUMENTATION.md#aes256-类) |
| `Settings` | 配置管理 | [文档](API_DOCUMENTATION.md#settings-类) |
| `Packet` | 数据包处理 | [文档](API_DOCUMENTATION.md#packet-类) |

### 常用方法

| 方法 | 功能 | 示例 |
|------|------|------|
| `Encode2Bytes()` | 编码数据 | [示例](EXAMPLES.md#示例-1-简单的-ping-pong) |
| `DecodeFromBytes()` | 解码数据 | [示例](EXAMPLES.md#示例-1-简单的-ping-pong) |
| `ClientSocket.Send()` | 发送数据 | [示例](EXAMPLES.md#示例-2-发送和接收文本消息) |
| `Aes256.Encrypt()` | 加密数据 | [示例](EXAMPLES.md#示例-5-端到端加密通信) |
| `Aes256.Decrypt()` | 解密数据 | [示例](EXAMPLES.md#示例-5-端到端加密通信) |

---

## 📊 文档统计

| 文档 | 章节数 | 示例数 | 适合人群 |
|------|--------|--------|----------|
| API 文档 | 9 | 30+ | 开发者 |
| 快速入门 | 6 | 15+ | 初学者 |
| 代码示例 | 5 | 11 | 所有人 |

---

## 🔄 文档更新日志

### 2025-10-17
- ✅ 创建完整 API 文档
- ✅ 创建快速入门指南
- ✅ 创建代码示例集合
- ✅ 创建文档索引

---

## 💡 提示和技巧

### 高效使用文档

1. **使用浏览器搜索** - 按 `Ctrl+F` 在文档中快速查找
2. **书签常用页面** - 将常用文档加入书签
3. **按需阅读** - 不必从头到尾阅读，根据需要查找
4. **结合示例** - 理论结合实践，边学边做

### 学习建议

1. **从简单开始** - 先掌握基础，再学习高级功能
2. **动手实践** - 运行示例代码，修改参数观察效果
3. **查阅源码** - 文档结合源码，理解更深入
4. **循序渐进** - 不要急于求成，稳步前进

---

## 📞 获取帮助

如果文档无法解决您的问题：

1. 🔍 检查 [故障排除](API_DOCUMENTATION.md#故障排除) 部分
2. 💬 在 GitHub Issues 中搜索类似问题
3. 📝 提交新的 Issue，详细描述问题
4. 📧 联系项目维护者

---

## 🤝 贡献文档

发现文档错误或有改进建议？

1. Fork 项目
2. 修改文档
3. 提交 Pull Request
4. 等待审核

您的贡献将帮助更多开发者！

---

## 📜 许可证

本文档遵循 MIT 许可证，与项目保持一致。

---

## 🌟 关于本文档

- **版本**: 1.0
- **最后更新**: 2025-10-17
- **维护者**: AsyncRAT 开发团队
- **语言**: 简体中文

---

**祝您使用愉快！如有问题，请参阅上述文档或联系我们。**

---

**快速链接：**
- 📖 [完整 API 文档](API_DOCUMENTATION.md)
- 🚀 [快速入门指南](QUICK_START_GUIDE.md)
- 💻 [实用代码示例](EXAMPLES.md)
- 📂 [GitHub 仓库](https://github.com/NYAN-x-CAT/AsyncRAT-C-Sharp)

---

*Happy Coding! 🎉*
