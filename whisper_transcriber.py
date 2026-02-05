#!/usr/bin/env python3
"""
Whisper 语音转文字模块
当视频没有字幕时，使用 Whisper 自动生成字幕
"""

import os
import subprocess
from pathlib import Path

class WhisperTranscriber:
    """Whisper 转录器"""
    
    def __init__(self, model_size="base"):
        """
        初始化 Whisper 转录器
        
        Args:
            model_size: 模型大小 (tiny, base, small, medium, large)
                       - tiny: 最快，准确度较低
                       - base: 平衡速度和准确度（推荐）
                       - small: 更准确，稍慢
                       - medium/large: 最准确，但很慢
        """
        self.model_size = model_size
        self.temp_dir = Path("/tmp/video_notes")
        self.temp_dir.mkdir(exist_ok=True)
        
    def check_whisper_installed(self):
        """检查 Whisper 是否已安装"""
        try:
            result = subprocess.run(
                ["whisper", "--help"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def download_audio(self, video_url):
        """下载视频的音频部分"""
        print("🎵 正在下载音频...")
        
        audio_file = self.temp_dir / "audio.mp3"
        
        cmd = [
            "yt-dlp",
            "-x",  # 只下载音频
            "--audio-format", "mp3",
            "--audio-quality", "0",  # 最佳质量
            "-o", str(audio_file),
            video_url
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0 and audio_file.exists():
                print(f"✅ 音频下载成功: {audio_file}")
                return str(audio_file)
            else:
                print(f"❌ 音频下载失败: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            print("❌ 音频下载超时")
            return None
        except Exception as e:
            print(f"❌ 音频下载错误: {e}")
            return None
    
    def transcribe(self, audio_file, language="zh"):
        """
        使用 Whisper 转录音频
        
        Args:
            audio_file: 音频文件路径
            language: 语言代码 (zh=中文, en=英文, auto=自动检测)
        
        Returns:
            字幕文本 (SRT 格式)
        """
        print(f"🎤 正在使用 Whisper ({self.model_size}) 转录音频...")
        print(f"   语言: {language}")
        
        output_dir = self.temp_dir / "whisper_output"
        output_dir.mkdir(exist_ok=True)
        
        cmd = [
            "whisper",
            audio_file,
            "--model", self.model_size,
            "--output_format", "srt",
            "--output_dir", str(output_dir),
            "--verbose", "False"
        ]
        
        # 如果指定了语言，添加语言参数
        if language and language != "auto":
            cmd.extend(["--language", language])
        
        try:
            print("⏳ 转录中，这可能需要几分钟...")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10分钟超时
            )
            
            if result.returncode == 0:
                # 查找生成的 SRT 文件
                srt_files = list(output_dir.glob("*.srt"))
                
                if srt_files:
                    srt_file = srt_files[0]
                    print(f"✅ 转录完成: {srt_file}")
                    
                    with open(srt_file, 'r', encoding='utf-8') as f:
                        return f.read()
                else:
                    print("❌ 未找到生成的字幕文件")
                    return None
            else:
                print(f"❌ Whisper 转录失败: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            print("❌ Whisper 转录超时（视频可能太长）")
            return None
        except Exception as e:
            print(f"❌ Whisper 转录错误: {e}")
            return None
    
    def transcribe_video(self, video_url, language="zh"):
        """
        完整流程：下载音频 + 转录
        
        Args:
            video_url: 视频网址
            language: 语言代码
        
        Returns:
            字幕文本 (SRT 格式)
        """
        # 1. 检查 Whisper 是否安装
        if not self.check_whisper_installed():
            print("❌ Whisper 未安装！")
            print("   安装方法: pip install openai-whisper")
            return None
        
        # 2. 下载音频
        audio_file = self.download_audio(video_url)
        if not audio_file:
            return None
        
        # 3. 转录
        subtitles = self.transcribe(audio_file, language)
        
        # 4. 清理临时文件
        try:
            os.remove(audio_file)
            print("🧹 已清理临时音频文件")
        except:
            pass
        
        return subtitles
    
    def cleanup(self):
        """清理所有临时文件"""
        import shutil
        try:
            shutil.rmtree(self.temp_dir)
            print("🧹 已清理所有临时文件")
        except:
            pass


def main():
    """测试 Whisper 转录功能"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python whisper_transcriber.py <视频网址>")
        sys.exit(1)
    
    video_url = sys.argv[1]
    
    # 创建转录器（使用 base 模型）
    transcriber = WhisperTranscriber(model_size="base")
    
    # 转录视频
    subtitles = transcriber.transcribe_video(video_url, language="zh")
    
    if subtitles:
        print("\n" + "="*60)
        print("字幕内容预览（前500字符）：")
        print("="*60)
        print(subtitles[:500])
        print("\n✅ 转录成功！")
    else:
        print("\n❌ 转录失败")
        sys.exit(1)


if __name__ == "__main__":
    main()
