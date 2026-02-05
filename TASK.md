# 开发任务：优化 video-notes-generator

## 项目概述

video-notes-generator 是一个视频笔记生成工具，使用 yt-dlp 提取视频字幕，然后用 Claude AI 分析生成详细笔记。

**当前版本**: v1 (快照: v1_20260205_221804)  
**目标版本**: v2 (优化版)

---

## 📋 优化需求

### 1. 添加错误重试机制 ⭐⭐⭐

**问题**: 网络不稳定时，yt-dlp 下载或 API 调用可能失败，导致整个流程中断。

**需求**:
- 为 yt-dlp 下载添加重试机制（最多 3 次，指数退避）
- 为 Claude API 调用添加重试机制（最多 3 次）
- 添加超时设置（下载 60s，API 30s）
- 失败时显示友好的错误信息

**实现位置**: `video_notes.py` 和 `whisper_transcriber.py`

---

### 2. 支持批量处理 ⭐⭐⭐

**问题**: 当前只能处理单个视频，处理多个视频需要多次运行。

**需求**:
- 支持从文件读取多个视频链接（每行一个）
- 支持命令行传入多个链接
- 批量处理时显示总进度（如 "处理中: 2/5"）
- 每个视频独立处理，一个失败不影响其他

**示例**:
```bash
# 方式 1: 从文件读取
python3 video_notes.py --batch videos.txt

# 方式 2: 命令行多个链接
python3 video_notes.py url1 url2 url3
```

---

### 3. 添加进度显示 ⭐⭐

**问题**: 处理大视频时用户不知道进度，体验不好。

**需求**:
- 显示当前步骤（下载字幕、分析内容、生成笔记）
- 显示处理进度百分比或进度条
- 使用 tqdm 或类似库实现

**示例输出**:
```
[1/3] 下载字幕... ✓
[2/3] 分析内容... ⣾ 45%
[3/3] 生成笔记... 
```

---

### 4. 完善错误处理 ⭐⭐

**问题**: 错误信息不够友好，不方便调试。

**需求**:
- 添加详细的日志记录（使用 logging 模块）
- 错误时保存错误日志到 `logs/` 目录
- 提供清晰的错误提示和解决建议

**示例**:
```
❌ 错误: 无法提取字幕
原因: 视频没有字幕
建议: 使用 --whisper 参数进行语音转文字
```

---

### 5. 配置文件优化 ⭐

**问题**: 配置项硬编码在代码中，不方便修改。

**需求**:
- 完善 `config.json` 配置文件
- 支持配置重试次数、超时时间、输出目录等
- 添加配置验证

**配置示例**:
```json
{
  "retry": {
    "max_attempts": 3,
    "timeout": 60
  },
  "output": {
    "dir": "./notes",
    "format": "markdown"
  },
  "api": {
    "model": "claude-3-5-sonnet-20241022",
    "max_tokens": 4000
  }
}
```

---

## 📁 项目结构

```
video-notes-generator/
├── video_notes.py           # 主程序（需要优化）
├── claude_analyzer.py       # Claude 分析器
├── whisper_transcriber.py   # Whisper 转录器（需要优化）
├── config.json              # 配置文件（需要完善）
├── README.md                # 文档（需要更新）
├── notes/                   # 输出目录
└── logs/                    # 日志目录（新增）
```

---

## 🔧 技术要求

### 依赖库
- `yt-dlp` - 视频下载和字幕提取
- `anthropic` - Claude API
- `requests` - HTTP 请求
- `tqdm` - 进度条（新增）
- `tenacity` - 重试机制（新增）

### 代码规范
- 使用 Python 3.8+
- 遵循 PEP 8 代码规范
- 添加类型注解
- 编写清晰的注释
- 函数保持简洁（不超过 50 行）

---

## ✅ 验收标准

### 功能测试
1. ✅ 单个视频处理成功
2. ✅ 批量处理 3 个视频成功
3. ✅ 网络中断时自动重试
4. ✅ 进度显示正常
5. ✅ 错误日志正确记录

### 性能要求
- 单个视频处理时间 < 2 分钟
- 批量处理不阻塞
- 内存占用 < 500MB

### 用户体验
- 错误提示清晰友好
- 进度显示实时更新
- 配置简单易懂

---

## 📝 实现步骤建议

### Step 1: 添加依赖
```bash
pip install tenacity tqdm
```

### Step 2: 实现重试机制
在 `video_notes.py` 中：
```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def download_with_retry(url):
    # 下载逻辑
    pass
```

### Step 3: 实现批量处理
添加 `process_batch()` 函数处理多个视频

### Step 4: 添加进度显示
使用 tqdm 显示进度

### Step 5: 完善错误处理
添加 logging 和错误日志

### Step 6: 更新配置文件
完善 config.json 并添加验证

### Step 7: 更新文档
更新 README.md 说明新功能

### Step 8: 测试
测试所有新功能

---

## 🎯 优先级

1. **P0 (必须)**: 错误重试机制、批量处理
2. **P1 (重要)**: 进度显示、错误处理
3. **P2 (可选)**: 配置文件优化

---

## 📚 参考资料

- yt-dlp 文档: https://github.com/yt-dlp/yt-dlp
- tenacity 文档: https://tenacity.readthedocs.io/
- tqdm 文档: https://tqdm.github.io/

---

## ⚠️ 注意事项

1. **保持向后兼容**: 原有的单视频处理功能不能破坏
2. **API Key 安全**: 不要在代码中硬编码 API Key
3. **错误处理**: 所有外部调用都要有 try-except
4. **资源清理**: 及时清理临时文件 **测试**: 每个功能都要测试

---

## ✨ 完成标志

当你完成所有优化后，请在项目根目录创建 `DONE.txt` 文件，内容包括：
- 完成的功能列表
- 测试结果
- 遇到的问题和解决方案
- 使用示例

---

**祝开发顺利！** 🚀
