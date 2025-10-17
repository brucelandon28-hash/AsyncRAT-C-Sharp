# AsyncRAT C# - 快速入门指南

## 目录
1. [环境要求](#环境要求)
2. [项目结构](#项目结构)
3. [快速开始](#快速开始)
4. [基础示例](#基础示例)
5. [常见任务](#常见任务)

---

## 环境要求

### 客户端
- .NET Framework 4.0 或更高版本
- Windows 操作系统

### 服务器
- .NET Framework 4.6 或更高版本
- Windows 操作系统
- Visual Studio 2019 或更高版本（用于编译）

---

## 项目结构

```
AsyncRAT-C#/
├── Client/                    # 客户端项目
│   ├── Algorithm/            # 加密算法
│   │   ├── Aes256.cs        # AES-256 加密
│   │   └── Sha256.cs        # SHA-256 哈希
│   ├── Connection/          # 网络连接
│   │   └── ClientSocket.cs  # 客户端套接字
│   ├── Handle Packet/       # 数据包处理
│   │   └── Packet.cs        # 数据包路由
│   ├── Helper/              # 辅助工具
│   ├── Install/             # 安装相关
│   ├── Settings.cs          # 客户端设置
│   └── Program.cs           # 程序入口
│
├── Server/                   # 服务器项目
│   ├── Algorithm/           # 加密算法
│   ├── Connection/          # 网络连接
│   ├── Forms/               # UI 窗体
│   ├── Handle Packet/       # 数据包处理
│   ├── Helper/              # 辅助工具
│   ├── Settings.cs          # 服务器设置
│   └── Program.cs           # 程序入口
│
├── MessagePack/             # 序列化库
│   └── MessagePack/
│       ├── MsgPack.cs      # 核心序列化类
│       ├── BytesTools.cs   # 字节工具
│       ├── Zip.cs          # 压缩工具
│       └── ...
│
└── Plugin/                  # 插件模块
    ├── Chat/               # 聊天插件
    ├── FileManager/        # 文件管理插件
    ├── RemoteDesktop/      # 远程桌面插件
    └── ...
```

---

## 快速开始

### 1. 编译项目

#### 使用 Visual Studio
1. 打开 `AsyncRAT-Sharp.sln`
2. 选择 Release 配置
3. 构建解决方案（F6）

#### 输出文件
- `Server.exe` - 服务器端可执行文件
- `Client.exe` - 客户端可执行文件
- 各个插件 DLL 文件

### 2. 配置服务器

#### 生成证书
首次运行服务器时，会自动生成 SSL 证书：
- 证书路径: `ServerCertificate.p12`
- 用于客户端-服务器加密通信

#### 配置监听端口
```csharp
// 在服务器界面配置
端口: 6606, 7707, 8808  // 支持多端口监听
```

### 3. 构建客户端

使用服务器内置的 Builder 工具：

1. 打开服务器端界面
2. 进入 Builder 选项卡
3. 配置客户端选项：

```
服务器地址: 192.168.1.100
服务器端口: 6606
版本: 1.0
安装: 是/否
安装路径: AppData
文件名: Client.exe
密钥: (自动生成)
反分析: 是/否
混淆: 是/否
```

4. 点击 "构建" 生成客户端

---

## 基础示例

### 示例 1: 创建和发送 MsgPack 消息

```csharp
using MessagePackLib.MessagePack;

// 创建消息
MsgPack msgpack = new MsgPack();
msgpack.ForcePathObject("Packet").AsString = "ping";
msgpack.ForcePathObject("Message").AsString = "Hello Server";
msgpack.ForcePathObject("Timestamp").AsInteger = DateTimeOffset.Now.ToUnixTimeSeconds();

// 编码为字节数组
byte[] data = msgpack.Encode2Bytes();

// 发送（在客户端）
ClientSocket.Send(data);
```

### 示例 2: 接收和解析 MsgPack 消息

```csharp
using MessagePackLib.MessagePack;

// 接收的字节数据
byte[] receivedData = /* ... */;

// 解码
MsgPack msgpack = new MsgPack();
msgpack.DecodeFromBytes(receivedData);

// 读取数据
string packetType = msgpack.ForcePathObject("Packet").AsString;
string message = msgpack.ForcePathObject("Message").AsString;
long timestamp = msgpack.ForcePathObject("Timestamp").AsInteger;

Console.WriteLine($"类型: {packetType}");
Console.WriteLine($"消息: {message}");
Console.WriteLine($"时间戳: {timestamp}");
```

### 示例 3: 使用 AES-256 加密

```csharp
using Client.Algorithm;

// 创建加密对象
Aes256 aes = new Aes256("MySecretKey123");

// 加密文本
string plaintext = "Confidential Information";
string encrypted = aes.Encrypt(plaintext);
Console.WriteLine($"加密: {encrypted}");

// 解密文本
string decrypted = aes.Decrypt(encrypted);
Console.WriteLine($"解密: {decrypted}");

// 加密二进制数据
byte[] fileData = File.ReadAllBytes("document.pdf");
byte[] encryptedData = aes.Encrypt(fileData);
File.WriteAllBytes("document.encrypted", encryptedData);

// 解密二进制数据
byte[] decryptedData = aes.Decrypt(encryptedData);
File.WriteAllBytes("document.decrypted.pdf", decryptedData);
```

### 示例 4: 客户端连接流程

```csharp
using Client;
using Client.Connection;
using System;
using System.Threading;

class Program
{
    static void Main(string[] args)
    {
        // 1. 初始化设置
        if (!Settings.InitializeSettings())
        {
            Console.WriteLine("设置初始化失败");
            Environment.Exit(1);
        }

        // 2. 连接循环
        while (true)
        {
            try
            {
                if (!ClientSocket.IsConnected)
                {
                    Console.WriteLine("正在连接到服务器...");
                    ClientSocket.InitializeClient();
                    
                    if (ClientSocket.IsConnected)
                    {
                        Console.WriteLine("已连接!");
                    }
                    else
                    {
                        Console.WriteLine("连接失败，5秒后重试...");
                        Thread.Sleep(5000);
                    }
                }
                else
                {
                    // 保持连接活跃
                    Thread.Sleep(1000);
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"错误: {ex.Message}");
                ClientSocket.Reconnect();
                Thread.Sleep(5000);
            }
        }
    }
}
```

### 示例 5: 处理自定义数据包

```csharp
using Client.Handle_Packet;
using MessagePackLib.MessagePack;

// 扩展 Packet 类
public static class CustomPacket
{
    public static void HandleCustomCommand(MsgPack msgpack)
    {
        try
        {
            string command = msgpack.ForcePathObject("Command").AsString;
            
            switch (command)
            {
                case "GetSystemInfo":
                    SendSystemInfo();
                    break;
                    
                case "ExecuteCommand":
                    string cmd = msgpack.ForcePathObject("Cmd").AsString;
                    ExecuteCommand(cmd);
                    break;
                    
                default:
                    Console.WriteLine($"未知命令: {command}");
                    break;
            }
        }
        catch (Exception ex)
        {
            Packet.Error(ex.Message);
        }
    }
    
    private static void SendSystemInfo()
    {
        MsgPack response = new MsgPack();
        response.ForcePathObject("Packet").AsString = "SystemInfo";
        response.ForcePathObject("OS").AsString = Environment.OSVersion.ToString();
        response.ForcePathObject("CPU").AsString = Environment.ProcessorCount.ToString();
        response.ForcePathObject("User").AsString = Environment.UserName;
        
        ClientSocket.Send(response.Encode2Bytes());
    }
    
    private static void ExecuteCommand(string cmd)
    {
        // 实现命令执行逻辑
    }
}
```

---

## 常见任务

### 任务 1: 发送文件

#### 客户端发送文件

```csharp
using System.IO;
using MessagePackLib.MessagePack;

public static void SendFile(string filePath)
{
    if (!File.Exists(filePath))
    {
        Packet.Error($"文件不存在: {filePath}");
        return;
    }
    
    // 读取文件
    byte[] fileBytes = File.ReadAllBytes(filePath);
    string fileName = Path.GetFileName(filePath);
    
    // 创建消息
    MsgPack msgpack = new MsgPack();
    msgpack.ForcePathObject("Packet").AsString = "SendFile";
    msgpack.ForcePathObject("FileName").AsString = fileName;
    msgpack.ForcePathObject("FileSize").AsInteger = fileBytes.Length;
    msgpack.ForcePathObject("FileData").SetAsBytes(fileBytes);
    
    // 发送
    ClientSocket.Send(msgpack.Encode2Bytes());
}
```

#### 服务器接收文件

```csharp
public static void HandleFileReceive(MsgPack msgpack)
{
    string fileName = msgpack.ForcePathObject("FileName").AsString;
    long fileSize = msgpack.ForcePathObject("FileSize").AsInteger;
    byte[] fileData = msgpack.ForcePathObject("FileData").GetAsBytes();
    
    // 保存文件
    string savePath = Path.Combine(Application.StartupPath, "Downloads", fileName);
    Directory.CreateDirectory(Path.GetDirectoryName(savePath));
    File.WriteAllBytes(savePath, fileData);
    
    Console.WriteLine($"接收文件: {fileName} ({fileSize} 字节)");
}
```

### 任务 2: 实现心跳检测

#### 客户端心跳

```csharp
using System.Threading;
using MessagePackLib.MessagePack;

public class HeartbeatManager
{
    private static Timer heartbeatTimer;
    
    public static void StartHeartbeat()
    {
        heartbeatTimer = new Timer(SendHeartbeat, null, 0, 10000); // 每10秒
    }
    
    private static void SendHeartbeat(object state)
    {
        if (!ClientSocket.IsConnected)
            return;
            
        try
        {
            MsgPack msgpack = new MsgPack();
            msgpack.ForcePathObject("Packet").AsString = "Heartbeat";
            msgpack.ForcePathObject("Timestamp").AsInteger = DateTimeOffset.Now.ToUnixTimeSeconds();
            
            ClientSocket.Send(msgpack.Encode2Bytes());
        }
        catch (Exception ex)
        {
            Console.WriteLine($"心跳发送失败: {ex.Message}");
        }
    }
    
    public static void StopHeartbeat()
    {
        heartbeatTimer?.Dispose();
    }
}
```

#### 服务器处理心跳

```csharp
public static void HandleHeartbeat(MsgPack msgpack, Client client)
{
    long timestamp = msgpack.ForcePathObject("Timestamp").AsInteger;
    client.LastHeartbeat = DateTimeOffset.FromUnixTimeSeconds(timestamp).DateTime;
    
    // 更新客户端状态
    Console.WriteLine($"客户端心跳: {client.ID} at {client.LastHeartbeat}");
}
```

### 任务 3: 创建简单插件

#### 插件项目结构

```
MyPlugin/
├── Plugin.cs          # 主插件类
├── MyPlugin.csproj   # 项目文件
└── Properties/
    └── AssemblyInfo.cs
```

#### Plugin.cs 示例

```csharp
using System;
using System.Net.Sockets;
using System.Security.Cryptography.X509Certificates;
using MessagePackLib.MessagePack;
using System.Net.Security;

namespace Plugin
{
    public class Plugin
    {
        private Socket socket;
        private SslStream sslStream;
        
        public void Run(
            Socket tcpSocket,
            X509Certificate2 certificate,
            string hwid,
            byte[] msgpackBytes,
            string currentApp,
            string mutex,
            string bdos,
            string install)
        {
            this.socket = tcpSocket;
            this.sslStream = new SslStream(new NetworkStream(socket, false));
            
            try
            {
                // 解析参数
                MsgPack msgpack = new MsgPack();
                msgpack.DecodeFromBytes(msgpackBytes);
                
                string action = msgpack.ForcePathObject("Action").AsString;
                
                // 执行操作
                switch (action)
                {
                    case "GetInfo":
                        SendInfo(hwid);
                        break;
                        
                    case "DoWork":
                        PerformWork();
                        break;
                        
                    default:
                        SendError($"未知操作: {action}");
                        break;
                }
                
                // 发送完成信号
                SendComplete();
            }
            catch (Exception ex)
            {
                SendError(ex.Message);
            }
        }
        
        private void SendInfo(string hwid)
        {
            MsgPack response = new MsgPack();
            response.ForcePathObject("Packet").AsString = "PluginResponse";
            response.ForcePathObject("Plugin").AsString = "MyPlugin";
            response.ForcePathObject("HWID").AsString = hwid;
            response.ForcePathObject("Data").AsString = "插件信息数据";
            
            Send(response.Encode2Bytes());
        }
        
        private void PerformWork()
        {
            // 执行插件的主要功能
            MsgPack response = new MsgPack();
            response.ForcePathObject("Packet").AsString = "PluginResponse";
            response.ForcePathObject("Plugin").AsString = "MyPlugin";
            response.ForcePathObject("Result").AsString = "工作完成";
            
            Send(response.Encode2Bytes());
        }
        
        private void SendComplete()
        {
            MsgPack msgpack = new MsgPack();
            msgpack.ForcePathObject("Packet").AsString = "Received";
            Send(msgpack.Encode2Bytes());
        }
        
        private void SendError(string error)
        {
            MsgPack msgpack = new MsgPack();
            msgpack.ForcePathObject("Packet").AsString = "Error";
            msgpack.ForcePathObject("Error").AsString = error;
            Send(msgpack.Encode2Bytes());
        }
        
        private void Send(byte[] data)
        {
            byte[] buffersize = BitConverter.GetBytes(data.Length);
            socket.Poll(-1, SelectMode.SelectWrite);
            sslStream.Write(buffersize, 0, buffersize.Length);
            sslStream.Write(data, 0, data.Length);
            sslStream.Flush();
        }
    }
}
```

### 任务 4: 数据压缩和解压缩

```csharp
using MessagePackLib.MessagePack;
using System.IO;

public class CompressionExample
{
    public static void CompressAndSend(string largeText)
    {
        // 转换为字节
        byte[] textBytes = System.Text.Encoding.UTF8.GetBytes(largeText);
        
        // 压缩
        byte[] compressed = Zip.Compress(textBytes);
        
        Console.WriteLine($"原始大小: {textBytes.Length} 字节");
        Console.WriteLine($"压缩后: {compressed.Length} 字节");
        Console.WriteLine($"压缩率: {(1 - (double)compressed.Length / textBytes.Length) * 100:F2}%");
        
        // 发送压缩数据
        MsgPack msgpack = new MsgPack();
        msgpack.ForcePathObject("Packet").AsString = "CompressedData";
        msgpack.ForcePathObject("Data").SetAsBytes(compressed);
        
        ClientSocket.Send(msgpack.Encode2Bytes());
    }
    
    public static string ReceiveAndDecompress(byte[] compressedData)
    {
        // 解压缩
        byte[] decompressed = Zip.Decompress(compressedData);
        
        // 转换为文本
        string text = System.Text.Encoding.UTF8.GetString(decompressed);
        
        return text;
    }
}
```

### 任务 5: 线程安全的数据访问

```csharp
using System.Collections.Generic;
using System.Threading;

public class ThreadSafeClientManager
{
    private static List<ClientInfo> clients = new List<ClientInfo>();
    private static object lockObject = new object();
    
    public static void AddClient(ClientInfo client)
    {
        lock (lockObject)
        {
            clients.Add(client);
            Console.WriteLine($"添加客户端: {client.ID} (总数: {clients.Count})");
        }
    }
    
    public static void RemoveClient(string clientId)
    {
        lock (lockObject)
        {
            clients.RemoveAll(c => c.ID == clientId);
            Console.WriteLine($"移除客户端: {clientId} (总数: {clients.Count})");
        }
    }
    
    public static ClientInfo GetClient(string clientId)
    {
        lock (lockObject)
        {
            return clients.Find(c => c.ID == clientId);
        }
    }
    
    public static List<ClientInfo> GetAllClients()
    {
        lock (lockObject)
        {
            // 返回副本以避免外部修改
            return new List<ClientInfo>(clients);
        }
    }
}

public class ClientInfo
{
    public string ID { get; set; }
    public string IP { get; set; }
    public DateTime ConnectedAt { get; set; }
    public DateTime LastHeartbeat { get; set; }
}
```

---

## 调试技巧

### 1. 启用详细日志

```csharp
#if DEBUG
    Console.WriteLine($"[DEBUG] 发送数据包: {packetType}");
    Console.WriteLine($"[DEBUG] 数据大小: {data.Length} 字节");
#endif
```

### 2. 监控网络流量

```csharp
public static void MonitorTraffic()
{
    lock (Settings.LockReceivedSendValue)
    {
        Console.WriteLine($"发送: {Settings.SentValue / 1024} KB");
        Console.WriteLine($"接收: {Settings.ReceivedValue / 1024} KB");
    }
}
```

### 3. 捕获和记录异常

```csharp
public static void SafeExecute(Action action, string context)
{
    try
    {
        action();
    }
    catch (Exception ex)
    {
        string errorMsg = $"[{context}] 错误: {ex.Message}\n堆栈跟踪:\n{ex.StackTrace}";
        Console.WriteLine(errorMsg);
        File.AppendAllText("error.log", $"{DateTime.Now}: {errorMsg}\n\n");
    }
}
```

---

## 性能优化建议

### 1. 批量发送数据

```csharp
// 不推荐：逐个发送
for (int i = 0; i < 100; i++)
{
    SendSingleItem(items[i]);
}

// 推荐：批量发送
MsgPack msgpack = new MsgPack();
msgpack.ForcePathObject("Packet").AsString = "BatchData";
for (int i = 0; i < items.Length; i++)
{
    msgpack.AsArray.Add(items[i]);
}
ClientSocket.Send(msgpack.Encode2Bytes());
```

### 2. 重用对象

```csharp
// 重用 MsgPack 对象
private static MsgPack reusableMsgPack = new MsgPack();

public static void SendOptimized(string data)
{
    lock (reusableMsgPack)
    {
        reusableMsgPack.ForcePathObject("Packet").AsString = "Data";
        reusableMsgPack.ForcePathObject("Content").AsString = data;
        byte[] encoded = reusableMsgPack.Encode2Bytes();
        ClientSocket.Send(encoded);
    }
}
```

### 3. 异步处理

```csharp
public static async void ProcessDataAsync(byte[] data)
{
    await Task.Run(() =>
    {
        MsgPack msgpack = new MsgPack();
        msgpack.DecodeFromBytes(data);
        // 处理数据...
    });
}
```

---

## 安全最佳实践

### 1. 验证所有输入

```csharp
public static bool ValidatePacket(MsgPack msgpack)
{
    try
    {
        string packetType = msgpack.ForcePathObject("Packet").AsString;
        
        if (string.IsNullOrEmpty(packetType))
            return false;
            
        // 验证包类型在允许的列表中
        string[] allowedTypes = { "ping", "pong", "data", "file" };
        if (!allowedTypes.Contains(packetType))
            return false;
            
        return true;
    }
    catch
    {
        return false;
    }
}
```

### 2. 限制数据大小

```csharp
private const int MAX_PACKET_SIZE = 10 * 1024 * 1024; // 10 MB

public static bool CheckPacketSize(byte[] data)
{
    if (data.Length > MAX_PACKET_SIZE)
    {
        Console.WriteLine($"数据包过大: {data.Length} 字节");
        return false;
    }
    return true;
}
```

### 3. 实现超时机制

```csharp
public static bool SendWithTimeout(byte[] data, int timeoutMs = 5000)
{
    using (var cts = new CancellationTokenSource(timeoutMs))
    {
        try
        {
            var task = Task.Run(() => ClientSocket.Send(data), cts.Token);
            task.Wait(cts.Token);
            return true;
        }
        catch (OperationCanceledException)
        {
            Console.WriteLine("发送超时");
            return false;
        }
    }
}
```

---

## 故障排除清单

### 连接问题
- [ ] 检查防火墙设置
- [ ] 验证服务器地址和端口
- [ ] 确认网络连接
- [ ] 检查证书配置
- [ ] 查看错误日志

### 数据问题
- [ ] 验证 MsgPack 编码/解码
- [ ] 检查数据完整性
- [ ] 确认加密密钥匹配
- [ ] 测试压缩/解压缩
- [ ] 检查数据大小限制

### 性能问题
- [ ] 监控内存使用
- [ ] 检查网络带宽
- [ ] 优化数据包大小
- [ ] 使用批量发送
- [ ] 启用数据压缩

---

## 下一步

现在您已经了解了基础知识，可以：

1. 📖 阅读完整的 [API 文档](API_DOCUMENTATION.md)
2. 🔌 探索内置插件的源代码
3. 🛠️ 创建自定义插件
4. 🔒 加强安全措施
5. 📊 实现自定义监控和日志

---

## 获取帮助

如果遇到问题：

1. 查看 [API 文档](API_DOCUMENTATION.md)
2. 检查 GitHub Issues
3. 参考示例代码
4. 查看错误日志

---

*最后更新: 2025-10-17*
