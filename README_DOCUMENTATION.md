# AsyncRAT 完整文档指南

## 📚 文档概述

本文档集合为 AsyncRAT 项目提供全面的技术文档，包括 API 参考、函数说明、组件文档和使用指南。所有文档均以中文编写，包含详细的示例代码和使用说明。

## 📋 文档目录

### 1. [API 文档](./API_DOCUMENTATION.md) 📖
**主要内容:**
- 核心架构概述
- 加密算法 API (AES-256, SHA-256)
- 网络连接 API (ClientSocket, SSL连接)
- 消息包处理 API (MsgPack序列化)
- 插件系统 API
- 辅助工具 API
- 设置配置 API
- 完整使用示例

**适用对象:** 开发者、系统集成人员

### 2. [函数参考手册](./FUNCTION_REFERENCE.md) 🔧
**主要内容:**
- 加密算法函数详解
- 网络连接函数说明
- 消息处理函数参考
- 系统工具函数集合
- 文件操作函数
- 插件管理函数
- 安全验证函数
- 错误处理和日志函数

**适用对象:** 程序员、技术支持人员

### 3. [组件文档](./COMPONENT_DOCUMENTATION.md) 🧩
**主要内容:**
- 核心窗体组件 (Form1, FormBuilder)
- 功能模块组件 (RemoteDesktop, FileManager, ProcessManager等)
- 插件组件架构
- 辅助组件说明
- 自定义控件实现
- 组件集成示例

**适用对象:** UI开发者、插件开发者

## 🚀 快速开始

### 开发环境要求
- **开发工具:** Visual Studio 2019 或更高版本
- **框架版本:** 
  - .NET Framework 4.0+ (客户端)
  - .NET Framework 4.6+ (服务端)
- **操作系统:** Windows 7/8/10/11

### 基础使用流程

#### 1. 服务端启动
```csharp
// 初始化主窗体
Form1 mainForm = new Form1();
Application.Run(mainForm);

// 启动监听服务
Server.Connection.Listen.Start();
```

#### 2. 客户端连接
```csharp
// 初始化设置
if (Settings.InitializeSettings())
{
    // 建立连接
    ClientSocket.InitializeClient();
    
    // 发送客户端信息
    SendClientInfo();
}
```

#### 3. 插件使用
```csharp
// 加载并执行插件
PluginManager.LoadPlugin("FileManager", "plugins/FileManager.dll");
PluginManager.ExecuteFileManager(client, @"C:\");
```

## 📊 项目架构图

```
AsyncRAT 架构
├── Server (服务端)
│   ├── Forms/ (用户界面)
│   │   ├── Form1.cs (主控制面板)
│   │   ├── FormBuilder.cs (客户端生成器)
│   │   ├── FormRemoteDesktop.cs (远程桌面)
│   │   ├── FormFileManager.cs (文件管理)
│   │   └── ...
│   ├── Connection/ (网络连接)
│   ├── Handle Packet/ (消息处理)
│   ├── Algorithm/ (加密算法)
│   └── Helper/ (辅助工具)
├── Client (客户端)
│   ├── Connection/ (网络连接)
│   ├── Handle Packet/ (消息处理)
│   ├── Algorithm/ (加密算法)
│   ├── Helper/ (系统工具)
│   └── Install/ (安装模块)
├── Plugin/ (插件系统)
│   ├── FileManager/ (文件管理插件)
│   ├── RemoteDesktop/ (远程桌面插件)
│   ├── ProcessManager/ (进程管理插件)
│   └── ...
└── MessagePack/ (消息序列化)
```

## 🔑 核心功能特性

### 🛡️ 安全特性
- **AES-256 加密:** 所有通信数据使用军用级加密
- **HMAC 认证:** 消息完整性验证，防止篡改
- **SSL/TLS 连接:** 传输层安全保护
- **数字签名验证:** 确保客户端合法性
- **反虚拟机检测:** 可选的安全检测机制

### 🌐 网络功能
- **多服务器支持:** 支持配置多个服务器地址
- **域名解析:** 自动DNS解析，支持动态IP
- **断线重连:** 自动重连机制，保持连接稳定
- **心跳检测:** 实时连接状态监控
- **大文件传输:** 自动分块传输，支持大文件

### 🔧 远程控制
- **实时屏幕共享:** 高质量屏幕截图和控制
- **文件管理:** 完整的远程文件操作
- **进程管理:** 远程进程监控和控制
- **命令行访问:** 远程Shell执行
- **键盘记录:** 键盘输入监控
- **系统信息获取:** 详细的系统状态信息

### 🧩 插件系统
- **模块化设计:** 功能独立，易于扩展
- **动态加载:** 运行时插件加载和执行
- **标准接口:** 统一的插件开发接口
- **安全沙箱:** 插件隔离执行环境

## 📝 代码示例集合

### 基础连接示例
```csharp
// 客户端连接代码
public static void ConnectToServer()
{
    try
    {
        // 初始化加密
        Settings.aes256 = new Aes256(Settings.Key);
        
        // 建立连接
        ClientSocket.InitializeClient();
        
        if (ClientSocket.IsConnected)
        {
            Console.WriteLine("连接成功");
            
            // 发送客户端信息
            MsgPack clientInfo = CreateClientInfo();
            ClientSocket.Send(clientInfo.Encode2Bytes());
        }
    }
    catch (Exception ex)
    {
        Console.WriteLine($"连接失败: {ex.Message}");
    }
}
```

### 插件开发示例
```csharp
// 自定义插件实现
namespace Plugin
{
    public class SystemMonitor
    {
        public void Run(Socket socket, X509Certificate2 certificate, string hwid, 
                       byte[] msgPack, Mutex mutex, string mtx, string bdos, string install)
        {
            // 初始化插件
            Plugin.Socket = socket;
            
            // 解析命令
            MsgPack unpack = new MsgPack();
            unpack.DecodeFromBytes(msgPack);
            
            string command = unpack.ForcePathObject("Command").AsString;
            
            switch (command)
            {
                case "GetCPUUsage":
                    SendCPUUsage();
                    break;
                case "GetMemoryInfo":
                    SendMemoryInfo();
                    break;
            }
        }
        
        private void SendCPUUsage()
        {
            // 获取CPU使用率
            float cpuUsage = GetCPUUsage();
            
            MsgPack response = new MsgPack();
            response.ForcePathObject("Packet").AsString = "SystemMonitor";
            response.ForcePathObject("Type").AsString = "CPUUsage";
            response.ForcePathObject("Value").AsFloat = cpuUsage;
            
            Connection.Send(response.Encode2Bytes());
        }
    }
}
```

### 服务端处理示例
```csharp
// 服务端消息处理
public class CustomMessageHandler
{
    public void HandleClientMessage(Clients client, MsgPack msgpack)
    {
        string packetType = msgpack.ForcePathObject("Packet").AsString;
        
        switch (packetType)
        {
            case "SystemMonitor":
                HandleSystemMonitor(client, msgpack);
                break;
                
            case "FileOperation":
                HandleFileOperation(client, msgpack);
                break;
                
            case "CustomCommand":
                HandleCustomCommand(client, msgpack);
                break;
        }
    }
    
    private void HandleSystemMonitor(Clients client, MsgPack msgpack)
    {
        string type = msgpack.ForcePathObject("Type").AsString;
        
        if (type == "CPUUsage")
        {
            float cpuUsage = (float)msgpack.ForcePathObject("Value").AsFloat;
            UpdateClientCPUUsage(client, cpuUsage);
        }
    }
}
```

## 🛠️ 开发指南

### 插件开发步骤
1. **创建插件项目**
   - 新建类库项目
   - 引用必要的命名空间
   - 实现Plugin接口

2. **实现核心功能**
   - 定义插件主逻辑
   - 处理消息通信
   - 实现错误处理

3. **测试和调试**
   - 本地测试插件功能
   - 网络通信测试
   - 异常情况处理

4. **部署和分发**
   - 编译生成DLL文件
   - 集成到服务端
   - 客户端自动下载

### 安全开发建议
1. **输入验证:** 所有用户输入必须验证
2. **权限检查:** 敏感操作需要权限验证
3. **异常处理:** 完善的错误处理机制
4. **日志记录:** 详细的操作日志
5. **资源管理:** 及时释放系统资源

## 🔍 故障排除

### 常见问题解决

#### 连接问题
```csharp
// 检查连接状态
if (!ClientSocket.IsConnected)
{
    // 检查网络配置
    Console.WriteLine($"服务器地址: {Settings.Hosts}");
    Console.WriteLine($"服务器端口: {Settings.Ports}");
    
    // 尝试重新连接
    ClientSocket.Reconnect();
    ClientSocket.InitializeClient();
}
```

#### 加密问题
```csharp
// 验证加密设置
try
{
    Aes256 aes = new Aes256(Settings.Key);
    string test = aes.Encrypt("test");
    string result = aes.Decrypt(test);
    
    if (result == "test")
    {
        Console.WriteLine("加密功能正常");
    }
}
catch (Exception ex)
{
    Console.WriteLine($"加密错误: {ex.Message}");
}
```

#### 插件问题
```csharp
// 检查插件状态
if (SetRegistry.GetValue(pluginHash) == null)
{
    Console.WriteLine("插件未安装，正在下载...");
    RequestPlugin(pluginHash);
}
else
{
    Console.WriteLine("插件已安装，正在执行...");
    ExecutePlugin(pluginHash, parameters);
}
```

## 📋 API 快速参考

### 核心类和方法

#### 加密类
```csharp
Aes256 aes = new Aes256("密钥");
string encrypted = aes.Encrypt("明文");
string decrypted = aes.Decrypt(encrypted);
```

#### 网络类
```csharp
ClientSocket.InitializeClient();  // 初始化连接
ClientSocket.Send(data);          // 发送数据
ClientSocket.Reconnect();         // 重新连接
```

#### 消息类
```csharp
MsgPack msg = new MsgPack();
msg.ForcePathObject("Key").AsString = "Value";
byte[] data = msg.Encode2Bytes();
```

#### 工具类
```csharp
bool isAdmin = Methods.IsAdmin();           // 检查管理员权限
string av = Methods.Antivirus();            // 获取杀毒软件
string hwid = HwidGen.HWID();              // 获取硬件ID
```

## 📞 技术支持

### 获取帮助
- **GitHub Issues:** 报告问题和功能请求
- **文档更新:** 定期查看文档更新
- **社区讨论:** 参与技术讨论

### 贡献指南
1. Fork 项目仓库
2. 创建功能分支
3. 提交代码更改
4. 创建 Pull Request
5. 代码审查和合并

## ⚖️ 法律声明

**重要提醒:** AsyncRAT 仅供教育和研究目的使用。使用者必须：

- ✅ 仅在自己拥有或有明确授权的系统上使用
- ✅ 遵守当地法律法规
- ✅ 承担使用后果的完全责任
- ❌ 不得用于恶意目的
- ❌ 不得在未授权的系统上使用

## 📄 许可证信息

本项目基于 MIT 许可证开源。详见 [LICENSE](LICENSE) 文件。

---

## 📚 文档版本历史

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| 1.0.0 | 2025-10-17 | 初始版本，完整API文档 |
| 1.0.1 | 2025-10-17 | 添加函数参考手册 |
| 1.0.2 | 2025-10-17 | 添加组件文档 |
| 1.0.3 | 2025-10-17 | 完善文档结构和示例 |

---

**文档维护:** AsyncRAT 开发团队  
**最后更新:** 2025年10月17日  
**文档语言:** 简体中文  

*本文档集合提供了 AsyncRAT 项目的完整技术文档。如有疑问或建议，请通过 GitHub Issues 联系我们。*