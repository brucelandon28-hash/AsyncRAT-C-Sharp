using Server.MessagePack;
using Server.Connection;
using System;
using System.Threading;
using System.Windows.Forms;

namespace Server.Handle_Packet
{
    /// <summary>
    /// 系统信息处理器 - 示例功能模块
    /// </summary>
    public class HandleSystemInfo
    {
        /// <summary>
        /// 处理系统信息数据包
        /// </summary>
        /// <param name="unpack_msgpack">解包的数据</param>
        /// <param name="client">客户端连接</param>
        public void Read(MsgPack unpack_msgpack, Clients client)
        {
            try
            {
                // 获取系统信息
                string computerName = unpack_msgpack.ForcePathObject("ComputerName").AsString;
                string osVersion = unpack_msgpack.ForcePathObject("OSVersion").AsString;
                string cpuInfo = unpack_msgpack.ForcePathObject("CPUInfo").AsString;
                string memoryInfo = unpack_msgpack.ForcePathObject("MemoryInfo").AsString;
                string diskInfo = unpack_msgpack.ForcePathObject("DiskInfo").AsString;
                
                // 在日志中显示系统信息
                string systemInfo = $"客户端 {client.Ip} 系统信息:\n" +
                                  $"计算机名: {computerName}\n" +
                                  $"操作系统: {osVersion}\n" +
                                  $"CPU: {cpuInfo}\n" +
                                  $"内存: {memoryInfo}\n" +
                                  $"磁盘: {diskInfo}";
                
                new HandleLogs().Addmsg(systemInfo, System.Drawing.Color.Blue);
                
                // 可以在这里添加更多处理逻辑
                // 比如保存到数据库、显示在界面上等
            }
            catch (Exception ex)
            {
                new HandleLogs().Addmsg($"处理系统信息时出错: {ex.Message}", System.Drawing.Color.Red);
            }
        }
        
        /// <summary>
        /// 请求客户端发送系统信息
        /// </summary>
        /// <param name="client">客户端连接</param>
        public void RequestSystemInfo(Clients client)
        {
            try
            {
                MsgPack msgpack = new MsgPack();
                msgpack.ForcePathObject("Packet").AsString = "GetSystemInfo";
                ThreadPool.QueueUserWorkItem(client.Send, msgpack.Encode2Bytes());
            }
            catch (Exception ex)
            {
                new HandleLogs().Addmsg($"请求系统信息失败: {ex.Message}", System.Drawing.Color.Red);
            }
        }
    }
}