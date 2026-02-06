#!/usr/bin/env python3
"""
Video Notes Generator - 视频笔记生成器 v2
自动从视频网址生成详细的结构化笔记
新增：错误重试、批量处理、进度显示
"""

import os
import sys
import json
import argparse
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from tqdm import tqdm

from claude_analyzer import ClaudeAnalyzer
from whisper_transcriber import WhisperTranscriber

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/video_notes.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VideoNotesGenerator:
    """视频笔记生成器 v2"""
    
    def __init__(self, config_path="config.json"):
        self.config = self.load_config(config_path)
        self.temp_dir = Path("/tmp/video_notes")
        self.temp_dir.mkdir(exist_ok=True)
        
        # 创建日志目录
        Path("logs").mkdir(exist_ok=True)
        
    def load_config(self, config_path):
        """加载配置"""
        default_config = {
            "output_dir": "./notes",
            "use_whisper": False,
            "claude_api_key": os.getenv("ANTHROPIC_API_KEY", ""),
            "max_video_length": 3600,
            "retry": {
                "max_attempts": 3,
                "download_timeout": 60,
                "api_timeout": 30
            }
        }
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logger.warning(f"加载配置文件失败，使用默认配置: {e}")
        
        return default_config
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((subprocess.TimeoutExpired, subprocess.CalledProcessError))
    )
    def extract_video_info(self, url):
        """提取视频信息（带重试）"""
        logger.info(f"提取视频信息: {url}")
        
        cmd = [
            "yt-dlp",
            "--skip-download",
            "--write-info-json",
            "--write-sub",
            "--sub-lang", "zh-Hans,zh-CN,en",
            "--convert-subs", "srt",
            "-o", str(self.temp_dir / "video"),
            url
        ]
        
        timeout = self.config["retry"]["download_timeout"]
        resulocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=True)
        
        # 读取视频信息
        info_file = self.temp_dir / "video.info.json"
        if info_file.exists():
            with open(info_file, 'r', encoding='utf-8') as f:
                info = json.load(f)
                return {
                    "title": info.get("title", "未知标题"),
                    "uploader": info.get("uploader", "未知UP主"),
                    "duration": info.get("duration", 0),
                    "description": info.get("description", ""),
                    "upload_date": info.get("uplate", ""),
                    "chapters": info.get("chapters", []),
                    "url": url
                }
        else:
            raise FileNotFoundError("无法获取视频信息文件")
    
    def extract_subtitles(self, url):
        """提取字幕"""
        logger.info("提取字幕...")
        
        # 检查是否有字幕文件
        subtitle_files = list(self.temp_dir.glob("video.*.srt"))
        
        if subtitle_files:
            logger.info(f"找到字幕文件: {subtitle_files[0]}")
            with open(subtitle_files[0], 'r', encoding='utf-8') as f:
                return f.read()
        else:
            logger.warning("没有找到字幕文件")
            
            if self.config.get("use_whisper"):
                logger.info("使用 Whisper 生成字幕...")
                return self.generate_subtitles_with_whisper(url)
            else:
                return None
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def generate_subtitles_with_whisper(self, url):
        """使用 Whisper 生成字幕（带重试）"""
        logger.info("使用 Whisper 生成字幕...")
        
        transcriber = WhisperTranscriber(model_size="base")
        subtitles = transcriber.transcribe_video(url, language="zh")
        
        if not subtitles:
            raise ValueError("Whisper 字幕生成失败")
        
        logger.info("Whisper 字幕生成成功")
        return subtitles
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def analyze_content(self, video_info, subtitles):
        """分析视频内容并生成笔记（带重试）"""
        logger.info("分析视频内容...")
        
        analyzer = ClaudeAnalyzer(self.config.get('claude_api_key'))
        notes = analyzer.analyze_video_content(video_info, subtitles)
        
        if not notes:
            raise ValueError("内容分析失败")
        
        return notes
    
    def generate_notes(self, url, output_file=None, progress_bar=None):
        """生成视频笔记"""
        try:
            logger.info(f"开始处理视频: {url}")
            
            # 更新进度
            if progress_bar:
                progress_bar.set_description("提取视频信息")
            
            # 1. 提取视频信息
            video_info = self.extract_video_info(url)
            logger.info(f"视频标题: {video_info['title']}")
            
            if progress_bar:
                progress_bar.update(33)
                progress_bar.set_description("提取字幕")
            
            # 2. 提取字幕
            subtitles = self.extract_subtitles(url)
            
            if progress_bar:
                progress_bar.update(33)
                progress_bar.set_description("分析内容")
            
            # 3. 分析内容生成笔记
            notes_content = self.analyze_content(video_info, subtitles)
            
            # 4. 生成完整笔记
            full_notes = self._format_full_notes(video_info, notes_content)
            
            # 5. 保存笔记
            if output_file is None:
                safe_title = "".join(c for c in video_info['title'] if c.isalnum() or c in (' ', '-', '_'))
                output_file = f"{safe_title[:50]}.md"
            
            output_path = Path(self.config['output_dir']) / output_file
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(full_notes)
            
            if progress_bar:
                progress_bar.update(34)
            
            logger.info(f"笔记已保存: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"处理视频失败 {url}: {e}", exc_info=True)
            return None
    
    def generate_notes_batch(self, urls: List[str], note_style="general"):
        """批量生成视频笔记"""
        logger.info(f"开始批量处理 {len(urls)} 个视频")
        
        results = []
        
        # 使用 tqdm 显示总体进度
        with tqdm(total=len(urls), desc="总进度", unit="video") as pbar:
            for i, url in enumerate(urls, 1):
                pbar.set_description(f"处理视频 {i}/{len(urls)}")
                
                # 为每个视频创建子进度条
                with tqdm(total=100, desc=f"  视频 {i}", leave=False, unit="%") as sub_pbar:
                    result = self.generate_notes(url, progress_bar=sub_pbar, note_style=note_style)
                    results.append({
                        "url": url,
                        "success": result is not None,
                        "output": result
                    })
                
                pbar.update(1)
        
        # 统计结果
        success_count = sum(1 for r in results if r["success"])
        logger.info(f"批量处理完成: {success_count}/{len(urls)} 成功")
        
        return results
    
    def _format_full_notes(self, video_info, notes_content, note_style="general"):
        """格式化完整笔记"""
        duration_min = int(video_info["duration"] // 60)
        duration_sec = int(video_info["duration"] % 60)
        
        style_names = {
            "general": "通用笔记",
            "reference": "资料整理",
            "tutorial": "项目教程",
            "summary": "快速摘要",
            "technical": "技术深度"
        }
        style_name = style_names.get(note_style, "通用笔记")
        
        notes = f"""# {video_info['title']}

## 📋 基本信息

- **UP主/作者：** {video_info['uploader']}
- **时长：** {duration_min:02d}:{duration_sec:02d}
- **视频地址：** {video_info['url']}
- **笔记类型：** {style_name}
- **生成时间：** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📝 视频简介

{video_info['description'][:500]}

---

{notes_content}

---

## 🔗 相关链接

- 原视频：{video_info['url']}

---

*本笔记由 Video Notes Generator v2 自动生成*
"""
        return notes

def load_urls_from_file(file_path: str) -> List[str]:
    """""
    urls = []
    with open(fpath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                urls.append(line)
    return urls

def main():
    parser = argparse.ArgumentParser(description='视频笔记生成器 v2')
    parser.add_argument('urls', nargs='*', help='视频网址（可以多个）')
    parser.add_argument('-o', '--output', help='输出文件名')
    parser.add_argument('--whisper', action='store_true', help='使用 Whisper 生成字幕')
    parser.add_argument('--config', default='config.json', help='配置文件路径')
    parser.add_argument('--batch', help='从文件批量处理（每行一个链接）')
    parser.add_argument('--style', 
                        choices=['general', 'reference', 'tutorial', 'summary', 'technical'],
                        default='general',
                        help='笔记风格: general(通用), reference(资料整理), tutorial(项目教程), summary(快速摘要), technical(技术深度)')
    
    args = parser.parse_args()
    
    # 创建生成器
    generator = VideoNotesGenerator(args.config)
    
    # 如果指定了 whisper，更新配置
    if args.whisper:
        generator.config['use_whisper'] = True
    
    try:
        # 显示笔记风格
        style_names = {
            "general": "通用笔记",
            "reference": "资料整理",
            "tutorial": "项目教程",
            "summary": "快速摘要",
            "technical": "技术深度"
        }
        print(f"\n📝 笔记风格: {style_names[args.style]}\n")
        
        # 批量处理模式
        if args.batch:
            urls = load_urls_from_file(args.batch)
            print(f"\n📋 从文件加载了 {len(urls)} 个视频链接\n")
            results = generator.generate_notes_batch(urls, note_style=args.style)
            
            # 显示结果
            print("\n" + "="*70)
            print("📊 批量处理结果:")
            print("="*70)
            for i, result in enumerate(results, 1):
                status = "✅" if result["success"] else "❌"
                print(f"{status} {i}. {result['url']}")
                if result["output"]:
                    print(f"   → {result['output']}")
            
            success_count = sum(1 for r in results if r["success"])
            print(f"\n总计: {success_count}/{len(results)} 成功")
            
            return 0 if success_count == len(results) else 1
        
        # 多个链接模式
        elif len(args.urls) > 1:
            print(f"\n📋 处理 {len(args.urls)} 个视频\n")
            results = generator.generate_notes_batch(args.urls, note_style=args.style)
            
            success_count = sum(1 for r in results if r["success"])
            print(f"\n总计: {success_count}/{len(results)} 成功")
            
            return 0 if success_count == len(results) else 1
        
        # 单个视频模式
        elif len(args.urls) == 1:
            print(f"\n🚀 开始生成视频笔记\n")
            
            with tqdm(total=100, desc="处理进度", unit="%") as pbar:
                output_path = generator.generate_notes(args.urls[0], args.output, pbar, note_style=args.style)
            
            if output_path:
                print(f"\n🎉 成功！笔记已保存到: {output_path}")
                return 0
            else:
                print("\n❌ 生成笔记失败")
                return 1
        
        else:
            parser.print_help()
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
        return 130
    except Exception as e:
        logger.error(f"错误: {e}", exc_info=True)
        print(f"\n❌ 错误: {e}")
        print("💡 建议: 检查网络连接、视频链接是否有效、API Key 是否正确")
        return 1

if __name__ == "__main__":
    sys.exit(main())
