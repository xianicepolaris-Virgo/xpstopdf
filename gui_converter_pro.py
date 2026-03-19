"""
# 功能描述：超星 OXPS 转 PDF 图形化桌面软件 (现代化 UI 专业版)
# 核心架构：CustomTkinter (现代UI) + Threading (异步) + PyMuPDF (底层引擎)
# 运行环境：Python 3.10+ / Windows
"""

import os
import time
import threading
import logging
from pathlib import Path
import customtkinter as ctk
from tkinter import filedialog, messagebox
import fitz  # PyMuPDF

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- 全局 UI 主题配置 ---
ctk.set_appearance_mode("System")  # 自动跟随系统的深色/浅色模式
ctk.set_default_color_theme("blue")  # 现代蓝主题


class XpsToPdfAppPro(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("📚 超星 OXPS 极速转换器 Pro")

        # 窗口居中逻辑
        window_width = 600
        window_height = 320
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        center_x = int(screen_width / 2 - window_width / 2)
        center_y = int(screen_height / 2 - window_height / 2)
        self.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        self.resizable(False, False)

        self.input_file_path = None

        self._build_modern_ui()

    def _build_modern_ui(self):
        """构建现代化高颜值 UI 界面"""
        # 主容器卡片
        self.main_frame = ctk.CTkFrame(self, corner_radius=15)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # 大标题
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="OXPS 无损转换引擎",
            font=ctk.CTkFont(family="Microsoft YaHei", size=24, weight="bold")
        )
        self.title_label.pack(pady=(20, 10))

        # 副标题
        self.subtitle_label = ctk.CTkLabel(
            self.main_frame,
            text="基于底层二进制流协议重组，零画质损失",
            font=ctk.CTkFont(family="Microsoft YaHei", size=12),
            text_color="gray"
        )
        self.subtitle_label.pack(pady=(0, 20))

        # 文件选择交互区 (横向布局)
        self.file_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.file_frame.pack(fill="x", padx=30, pady=10)

        self.btn_select = ctk.CTkButton(
            self.file_frame,
            text="📁 选择本地 OXPS",
            font=ctk.CTkFont(family="Microsoft YaHei", size=13, weight="bold"),
            command=self.handle_select_file,
            width=140,
            height=35
        )
        self.btn_select.pack(side="left", padx=(0, 15))

        self.lbl_file_path = ctk.CTkLabel(
            self.file_frame,
            text="等待载入文件...",
            font=ctk.CTkFont(family="Microsoft YaHei", size=12),
            text_color="gray",
            anchor="w"
        )
        self.lbl_file_path.pack(side="left", fill="x", expand=True)

        # 状态提示区
        self.lbl_status = ctk.CTkLabel(
            self.main_frame,
            text="就绪",
            font=ctk.CTkFont(family="Microsoft YaHei", size=13, weight="bold"),
            text_color="#1f6aa5"  # 默认蓝色
        )
        self.lbl_status.pack(pady=(15, 5))

        # 底部巨大动作按钮
        self.btn_convert = ctk.CTkButton(
            self.main_frame,
            text="🚀 立即极速转换",
            font=ctk.CTkFont(family="Microsoft YaHei", size=15, weight="bold"),
            command=self.start_conversion,
            state="disabled",
            height=45,
            corner_radius=8,
            fg_color="#2FA572",  # 优雅的翠绿色
            hover_color="#106A43"
        )
        self.btn_convert.pack(fill="x", padx=30, pady=(0, 20))

    def handle_select_file(self):
        file_path = filedialog.askopenfilename(
            title="选择要转换的 OXPS 文件",
            filetypes=[("XPS 打印文件", "*.oxps *.xps"), ("所有文件", "*.*")]
        )
        if file_path:
            self.input_file_path = Path(file_path)
            display_text = str(self.input_file_path)
            if len(display_text) > 35:
                display_text = "..." + display_text[-32:]

            self.lbl_file_path.configure(text=display_text, text_color=("black", "white"))
            self.btn_convert.configure(state="normal")
            self.update_status("已锁定源文件，随时可点火", "#2FA572")

    def update_status(self, text: str, color: str = ""):
        # 使用 after 保证线程安全
        if color:
            self.after(0, lambda: self.lbl_status.configure(text=text, text_color=color))
        else:
            self.after(0, lambda: self.lbl_status.configure(text=text))

    def toggle_buttons(self, state: str):
        self.after(0, lambda: self.btn_select.configure(state=state))
        self.after(0, lambda: self.btn_convert.configure(state=state))

    def _get_file_size_mb(self, file_path: Path) -> float:
        return round(os.path.getsize(file_path) / (1024 * 1024), 2)

    def start_conversion(self):
        if not self.input_file_path or not self.input_file_path.exists():
            messagebox.showerror("错误", "源文件已丢失，请重新选择！")
            return

        self.toggle_buttons("disabled")
        # 橙色警告色，提示正在进行高负荷运算
        self.update_status("⚡ 引擎全开，正在进行深度无损压缩封装...", "#E67E22")

        # 守护线程接管算力
        thread = threading.Thread(target=self._conversion_task, daemon=True)
        thread.start()

    def _conversion_task(self):
        try:
            output_path = self.input_file_path.with_suffix('.pdf')
            start_time = time.time()

            # 1. 打开 OXPS
            xps_doc = fitz.open(self.input_file_path)

            # 2. 内存协议重组
            pdf_bytes = xps_doc.convert_to_pdf()
            pdf_doc = fitz.open("pdf", pdf_bytes)

            # 3. 深度无损压缩落地
            pdf_doc.save(
                output_path,
                garbage=4,
                deflate=True,
                clean=True
            )

            pdf_doc.close()
            xps_doc.close()

            elapsed = round(time.time() - start_time, 2)
            final_size = self._get_file_size_mb(output_path)

            self.update_status(f"🎉 转换完美成功！耗时: {elapsed} 秒 | 体积: {final_size} MB", "#2FA572")
            self.after(0, lambda: messagebox.showinfo("任务完成", f"高清晰度 PDF 已生成！\n\n存放位置:\n{output_path}"))

        except Exception as e:
            logging.error(f"转换崩溃: {e}")
            self.update_status("❌ 转换引擎发生致命错误", "#E74C3C")
            self.after(0, lambda: messagebox.showerror("崩溃日志", f"错误详情：\n{e}"))

        finally:
            self.toggle_buttons("normal")


if __name__ == "__main__":
    app = XpsToPdfAppPro()
    app.mainloop()