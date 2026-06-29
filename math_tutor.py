"""
数学教学软件 - Math Tutor
教授加减乘除运算，适合儿童学习数学
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import time


class MathTutor:
    """主应用类"""

    # 颜色方案 - 柔和儿童友好色
    COLORS = {
        "bg": "#F0F4FF",
        "card": "#FFFFFF",
        "primary": "#4A90D9",
        "success": "#52C41A",
        "danger": "#FF4D4F",
        "warning": "#FAAD14",
        "text": "#2C3E50",
        "text_light": "#7F8C8D",
        "border": "#E8ECF1",
        "correct_bg": "#F6FFED",
        "wrong_bg": "#FFF2F0",
    }

    OPS = {
        "+": {"name": "加法", "symbol": "+"},
        "-": {"name": "减法", "symbol": "-"},
        "×": {"name": "乘法", "symbol": "×"},
        "÷": {"name": "除法", "symbol": "÷"},
    }

    DIFFICULTIES = {
        "easy": {
            "name": "简单 [易]",
            "desc": "10以内的运算",
            "ranges": {"+": (1, 10), "-": (1, 10), "×": (1, 5), "÷": (1, 5)},
            "time": 15,
        },
        "medium": {
            "name": "中等 [中]",
            "desc": "100以内的运算",
            "ranges": {"+": (1, 50), "-": (1, 50), "×": (1, 9), "÷": (1, 9)},
            "time": 20,
        },
        "hard": {
            "name": "困难 [难]",
            "desc": "1000以内的运算",
            "ranges": {"+": (1, 500), "-": (1, 500), "×": (2, 12), "÷": (2, 12)},
            "time": 30,
        },
    }

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("= 数学小教练 =")
        self.root.geometry("820x680")
        self.root.minsize(700, 600)
        self.root.configure(bg=self.COLORS["bg"])

        # 尝试设置图标
        try:
            self.root.iconbitmap(default="")
        except Exception:
            pass

        # 居中窗口
        self._center_window()

        # 游戏状态
        self.score = 0
        self.total = 0
        self.wrong = 0
        self.streak = 0
        self.best_streak = 0
        self.session_history = []
        self.current_op = "+"
        self.current_diff = "easy"
        self.answer = 0
        self.question_start = 0
        self.session_start = time.time()
        self._after_ids = []  # after 回调 ID 管理（防止堆积）

        # 设置样式
        self._setup_styles()

        # 构建UI
        self._build_header()
        self._build_settings()
        self._build_game_area()
        self._build_scoreboard()
        self._build_history()
        self._build_footer()

        # 初始化题目
        self.new_question()

        # 键盘绑定
        self.root.bind("<Return>", lambda e: self.check_answer())
        self.root.bind("<KP_Enter>", lambda e: self.check_answer())
        self._focus_input()

        self.root.mainloop()

    def _center_window(self):
        self.root.update_idletasks()
        w, h = 820, 680
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.COLORS["bg"])
        style.configure("Card.TFrame", background=self.COLORS["card"],
                        relief="solid", borderwidth=1)
        style.configure("TLabel", background=self.COLORS["bg"],
                        foreground=self.COLORS["text"], font=("Microsoft YaHei", 10))
        style.configure("TButton", font=("Microsoft YaHei", 10),
                        padding=(12, 6))
        style.map("TButton",
                  background=[("active", "#E8F0FE")])

    # ========== UI 构建 ==========

    def _build_header(self):
        """顶部标题栏"""
        header = tk.Frame(self.root, bg=self.COLORS["primary"], height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="~ 数学小教练 ~",
            font=("Microsoft YaHei", 22, "bold"),
            bg=self.COLORS["primary"],
            fg="white",
        ).pack(side="left", padx=20, pady=10)

        self.time_label = tk.Label(
            header,
            text="⏱ 00:00",
            font=("Microsoft YaHei", 12),
            bg=self.COLORS["primary"],
            fg="white",
        )
        self.time_label.pack(side="right", padx=20)

        # 更新计时器
        self._update_timer()

    def _build_settings(self):
        """设置区域 - 选择难度和运算"""
        settings_frame = tk.Frame(self.root, bg=self.COLORS["bg"])
        settings_frame.pack(fill="x", padx=16, pady=(12, 4))

        # 运算选择
        op_frame = tk.LabelFrame(
            settings_frame, text="选择运算", font=("Microsoft YaHei", 10, "bold"),
            bg=self.COLORS["bg"], fg=self.COLORS["text"],
            relief="groove", padx=8, pady=6
        )
        op_frame.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.op_buttons = {}
        for i, (sym, info) in enumerate(self.OPS.items()):
            btn = tk.Button(
                op_frame,
                text=f" {sym}  {info['name']} ",
                font=("Microsoft YaHei", 11),
                bg="#E8F0FE",
                fg=self.COLORS["text"],
                relief="flat",
                padx=12, pady=4,
                cursor="hand2",
                command=lambda op=sym: self._select_op(op),
            )
            btn.pack(side="left", padx=4, pady=2)
            self.op_buttons[sym] = btn
        self._select_op("+")

        # 难度选择
        diff_frame = tk.LabelFrame(
            settings_frame, text="选择难度", font=("Microsoft YaHei", 10, "bold"),
            bg=self.COLORS["bg"], fg=self.COLORS["text"],
            relief="groove", padx=8, pady=6
        )
        diff_frame.pack(side="right", fill="x", expand=True, padx=(8, 0))

        self.diff_buttons = {}
        for key, info in self.DIFFICULTIES.items():
            btn = tk.Button(
                diff_frame,
                text=info["name"],
                font=("Microsoft YaHei", 10),
                bg="#FFF7E6",
                fg=self.COLORS["text"],
                relief="flat",
                padx=10, pady=3,
                cursor="hand2",
                command=lambda d=key: self._select_diff(d),
            )
            btn.pack(side="left", padx=4, pady=2)
            self.diff_buttons[key] = btn
        self._select_diff("easy")

    def _build_game_area(self):
        """题目展示与作答区域"""
        game_frame = tk.Frame(self.root, bg=self.COLORS["bg"])
        game_frame.pack(pady=10, padx=16, fill="x")

        # 题目卡片
        card = tk.Frame(
            game_frame, bg=self.COLORS["card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill="x", pady=4)
        card.pack_propagate(False)
        card.configure(height=160)

        inner = tk.Frame(card, bg=self.COLORS["card"])
        inner.pack(expand=True)

        # 题目进度
        self.progress_label = tk.Label(
            inner, text="第 1 题",
            font=("Microsoft YaHei", 11),
            bg=self.COLORS["card"], fg=self.COLORS["text_light"],
        )
        self.progress_label.pack(pady=(16, 0))

        # 题目文本
        self.question_label = tk.Label(
            inner, text="",
            font=("Microsoft YaHei", 38, "bold"),
            bg=self.COLORS["card"], fg=self.COLORS["text"],
        )
        self.question_label.pack(pady=(4, 10))

        # 输入区域
        input_frame = tk.Frame(inner, bg=self.COLORS["card"])
        input_frame.pack()

        self.answer_entry = tk.Entry(
            input_frame,
            font=("Microsoft YaHei", 18),
            width=12,
            justify="center",
            relief="solid",
            borderwidth=1,
            highlightthickness=2,
            highlightcolor=self.COLORS["primary"],
            highlightbackground=self.COLORS["border"],
        )
        self.answer_entry.pack(side="left", ipady=4)

        submit_btn = tk.Button(
            input_frame,
            text="✓ 确认",
            font=("Microsoft YaHei", 13, "bold"),
            bg=self.COLORS["primary"],
            fg="white",
            relief="flat",
            padx=20, pady=5,
            cursor="hand2",
            command=self.check_answer,
        )
        submit_btn.pack(side="left", padx=(12, 0))

        # 反馈标签
        self.feedback_label = tk.Label(
            inner, text="",
            font=("Microsoft YaHei", 13, "bold"),
            bg=self.COLORS["card"],
        )
        self.feedback_label.pack(pady=(6, 10))

    def _build_scoreboard(self):
        """计分板"""
        score_frame = tk.Frame(self.root, bg=self.COLORS["bg"])
        score_frame.pack(pady=6, padx=16, fill="x")

        # 四个计分卡片
        scores = [
            ("correct", "[V] 正确", "0", "#F6FFED", "#52C41A"),
            ("wrong", "[X] 错误", "0", "#FFF2F0", "#FF4D4F"),
            ("accuracy", "[*] 正确率", "0%", "#FFFBE6", "#FAAD14"),
            ("streak", "[~] 连胜", "0", "#F0F5FF", "#4A90D9"),
        ]

        for i, (key, label, val, bg, fg) in enumerate(scores):
            card = tk.Frame(
                score_frame, bg=bg,
                highlightbackground=self.COLORS["border"],
                highlightthickness=1,
            )
            card.pack(side="left", fill="x", expand=True,
                      padx=4, ipady=8)

            tk.Label(
                card, text=label,
                font=("Microsoft YaHei", 10),
                bg=bg, fg=self.COLORS["text_light"],
            ).pack(pady=(8, 0))

            lbl = tk.Label(
                card, text=val,
                font=("Microsoft YaHei", 22, "bold"),
                bg=bg, fg=fg,
            )
            lbl.pack(pady=(0, 6))
            setattr(self, f"score_{key}", lbl)

    def _build_history(self):
        """最近答题记录"""
        history_frame = tk.LabelFrame(
            self.root, text="== 答题记录 ==",
            font=("Microsoft YaHei", 10, "bold"),
            bg=self.COLORS["bg"], fg=self.COLORS["text"],
            relief="groove", padx=8, pady=6,
        )
        history_frame.pack(padx=16, pady=4, fill="both", expand=True)

        # 带滚动条的历史列表
        inner_frame = tk.Frame(history_frame, bg=self.COLORS["bg"])
        inner_frame.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            inner_frame, bg=self.COLORS["bg"],
            highlightthickness=0,
        )
        scrollbar = tk.Scrollbar(
            inner_frame, orient="vertical", command=canvas.yview
        )
        self.history_container = tk.Frame(canvas, bg=self.COLORS["bg"])

        self.history_container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=self.history_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 鼠标滚轮支持
        def _on_mousewheel(event):
            canvas.yview_scroll(-1 * (event.delta // 120), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel, add="+")

        # 初始提示
        self.history_placeholder = tk.Label(
            self.history_container,
            text="开始答题吧！记录会显示在这里 ✨",
            font=("Microsoft YaHei", 11),
            bg=self.COLORS["bg"], fg=self.COLORS["text_light"],
        )
        self.history_placeholder.pack(pady=20)

    def _build_footer(self):
        """底部信息栏"""
        footer = tk.Frame(self.root, bg=self.COLORS["bg"])
        footer.pack(side="bottom", fill="x", pady=(4, 8))

        tk.Button(
            footer,
            text="[换] 换一题",
            font=("Microsoft YaHei", 10),
            bg=self.COLORS["card"],
            fg=self.COLORS["text"],
            relief="flat",
            padx=16, pady=4,
            cursor="hand2",
            command=self.new_question,
        ).pack(side="left", padx=16)

        tk.Button(
            footer,
            text="[图] 查看统计",
            font=("Microsoft YaHei", 10),
            bg=self.COLORS["card"],
            fg=self.COLORS["text"],
            relief="flat",
            padx=16, pady=4,
            cursor="hand2",
            command=self.show_stats,
        ).pack(side="left", padx=4)

        tk.Button(
            footer,
            text="[清] 重置成绩",
            font=("Microsoft YaHei", 10),
            bg=self.COLORS["card"],
            fg=self.COLORS["danger"],
            relief="flat",
            padx=16, pady=4,
            cursor="hand2",
            command=self.reset_score,
        ).pack(side="right", padx=16)

    # ========== 核心逻辑 ==========

    def _safe_after(self, ms, callback):
        """安全的 after 调度，自动追踪 ID 以便清理"""
        aft_id = self.root.after(ms, lambda: self._run_after(aft_id, callback))
        self._after_ids.append(aft_id)
        return aft_id

    def _run_after(self, aft_id, callback):
        """执行 after 回调并清理 ID"""
        if aft_id in self._after_ids:
            self._after_ids.remove(aft_id)
        try:
            callback()
        except Exception:
            pass

    def _cancel_pending(self):
        """取消所有待执行的 after 回调"""
        for aft_id in self._after_ids:
            try:
                self.root.after_cancel(aft_id)
            except Exception:
                pass
        self._after_ids.clear()

    def _select_op(self, op):
        """选择运算符号"""
        self.current_op = op
        for sym, btn in self.op_buttons.items():
            if sym == op:
                btn.configure(bg=self.COLORS["primary"], fg="white")
            else:
                btn.configure(bg="#E8F0FE", fg=self.COLORS["text"])
        if hasattr(self, 'feedback_label'):
            self.new_question()

    def _select_diff(self, diff):
        """选择难度"""
        self.current_diff = diff
        for key, btn in self.diff_buttons.items():
            if key == diff:
                btn.configure(bg=self.COLORS["primary"], fg="white")
            else:
                btn.configure(bg="#FFF7E6", fg=self.COLORS["text"])
        if hasattr(self, 'feedback_label'):
            self.new_question()

    def _generate_question(self):
        """生成题目"""
        diff = self.DIFFICULTIES[self.current_diff]
        op = self.current_op
        lo, hi = diff["ranges"][op]

        if op == "+":
            a = random.randint(lo, hi)
            b = random.randint(lo, hi)
            answer = a + b
            text = f"{a}  +  {b}  =  ?"
        elif op == "-":
            # 保证结果非负
            a = random.randint(lo, hi)
            b = random.randint(lo, a) if lo <= a else random.randint(lo, hi)
            answer = a - b
            text = f"{a}  −  {b}  =  ?"
        elif op == "×":
            a = random.randint(lo, hi)
            b = random.randint(lo, hi)
            answer = a * b
            text = f"{a}  ×  {b}  =  ?"
        elif op == "÷":
            # 保证整除
            b = random.randint(lo, hi)
            # 让除法结果也在合理范围内
            max_result = max(lo, 2)
            result = random.randint(1, max_result)
            a = b * result
            answer = result
            text = f"{a}  ÷  {b}  =  ?"

        return text, answer

    def new_question(self):
        """生成新题目"""
        self._cancel_pending()
        self.feedback_label.config(text="")
        self.answer_entry.config(state="normal")
        self.answer_entry.delete(0, tk.END)

        try:
            text, self.answer = self._generate_question()
            self.question_label.config(text=text)
            self.progress_label.config(
                text=f"第 {self.total + 1} 题 | {self.DIFFICULTIES[self.current_diff]['desc']}"
            )
            self.question_start = time.time()
            self._focus_input()
            # 重置输入框颜色
            self.answer_entry.config(
                highlightcolor=self.COLORS["primary"],
                highlightbackground=self.COLORS["border"],
            )
        except Exception as e:
            messagebox.showerror("错误", f"生成题目失败: {e}")

    def check_answer(self):
        """检查答案"""
        user_input = self.answer_entry.get().strip()

        if not user_input:
            return

        try:
            user_answer = float(user_input)
            # 检查是否是整数答案
            if user_answer == int(user_answer):
                user_answer = int(user_answer)
        except ValueError:
            self._show_feedback("请输入有效数字！", self.COLORS["danger"])
            return

        self.total += 1
        is_correct = (user_answer == self.answer)

        if is_correct:
            self.score += 1
            self.streak += 1
            if self.streak > self.best_streak:
                self.best_streak = self.streak
            elapsed = time.time() - self.question_start
            bonus = "+1 ⚡" if elapsed < 3 else ""
            self._show_feedback(
                f"✅ 正确！{bonus}",
                self.COLORS["success"],
            )
            self.answer_entry.config(
                highlightcolor=self.COLORS["success"],
                highlightbackground=self.COLORS["success"],
            )
            self._animate_correct()
        else:
            self.wrong += 1
            self.streak = 0
            self._show_feedback(
                f"❌ 不对哦～ 正确答案是 {self.answer}",
                self.COLORS["danger"],
            )
            self.answer_entry.config(
                highlightcolor=self.COLORS["danger"],
                highlightbackground=self.COLORS["danger"],
            )

        # 记录历史
        self._add_history(is_correct)

        # 更新计分板
        self._update_scoreboard()

        # 自动下一题（1.2秒后）
        self._safe_after(1200, self.new_question)

    def _show_feedback(self, text, color):
        self.feedback_label.config(text=text, fg=color)

    def _animate_correct(self):
        """正确时闪烁反馈"""
        original = self.question_label.cget("fg")
        colors = ["#52C41A", original, "#52C41A", original]

        def _set_color(i):
            if i < len(colors):
                self.question_label.config(fg=colors[i])
                self._safe_after(150, lambda i=i: _set_color(i + 1))

        _set_color(0)

    def _add_history(self, is_correct):
        """添加历史记录"""
        self.history_placeholder.pack_forget()

        frame = tk.Frame(
            self.history_container,
            bg=self.COLORS["correct_bg"] if is_correct else self.COLORS["wrong_bg"],
        )
        frame.pack(fill="x", pady=2, padx=2)

        q_text = self.question_label.cget("text").replace("  =  ?", f"  =  {self.answer}")
        icon = "✅" if is_correct else "❌"
        tk.Label(
            frame,
            text=f"{icon}  {q_text}",
            font=("Microsoft YaHei", 11),
            bg=frame.cget("bg"),
            fg=self.COLORS["text"],
            anchor="w",
        ).pack(side="left", padx=10, pady=4)

        # 限制历史条目数量
        children = self.history_container.winfo_children()
        if len(children) > 50:
            children[0].destroy()

    def _update_scoreboard(self):
        """更新计分板"""
        accuracy = (self.score / self.total * 100) if self.total > 0 else 0
        self.score_correct.config(text=str(self.score))
        self.score_wrong.config(text=str(self.wrong))
        self.score_accuracy.config(text=f"{accuracy:.0f}%")
        self.score_streak.config(text=str(self.streak))

    def _update_timer(self):
        """更新会话计时"""
        elapsed = int(time.time() - self.session_start)
        mins, secs = divmod(elapsed, 60)
        self.time_label.config(text=f"⏱ {mins:02d}:{secs:02d}")
        self._safe_after(1000, self._update_timer)

    def _focus_input(self):
        """聚焦输入框"""
        self.answer_entry.focus_set()

    def reset_score(self):
        """重置成绩"""
        if messagebox.askyesno("确认重置", "确定要清除所有成绩记录吗？"):
            self.score = 0
            self.total = 0
            self.wrong = 0
            self.streak = 0
            self.best_streak = 0
            self.session_history.clear()
            self.session_start = time.time()
            self._update_scoreboard()

            # 清除历史显示
            for w in self.history_container.winfo_children():
                w.destroy()
            self.history_placeholder = tk.Label(
                self.history_container,
                text="开始答题吧！记录会显示在这里 ✨",
                font=("Microsoft YaHei", 11),
                bg=self.COLORS["bg"], fg=self.COLORS["text_light"],
            )
            self.history_placeholder.pack(pady=20)

            self.new_question()

    def show_stats(self):
        """显示详细统计"""
        if self.total == 0:
            messagebox.showinfo("统计", "还没有答题记录，先做一些题吧！~")
            return

        accuracy = self.score / self.total * 100
        elapsed = time.time() - self.session_start
        mins, secs = divmod(int(elapsed), 60)

        stats_text = (
            f"[图] 学习统计报告\n"
            f"{'=' * 24}\n\n"
            f"[时] 学习时长：{mins}分{secs}秒\n"
            f"[题] 总题数：{self.total} 题\n"
            f"[V] 正确：{self.score} 题\n"
            f"[X] 错误：{self.wrong} 题\n"
            f"[*] 正确率：{accuracy:.1f}%\n"
            f"[火] 最长连胜：{self.best_streak} 题\n\n"
        )

        # 评级
        if accuracy >= 90:
            rating = "[冠] 太棒了！你是数学小天才！"
        elif accuracy >= 75:
            rating = "[星] 非常好！继续加油！"
        elif accuracy >= 60:
            rating = "[OK] 不错哦，再多练习就更好了！"
        elif accuracy >= 40:
            rating = "[力] 加油，你可以做得更好！"
        else:
            rating = "[书] 没关系，多练习就会进步的！"
        stats_text += rating

        # 按运算统计
        if self.session_history:
            stats_text += "\n\n" + self._get_op_stats()

        messagebox.showinfo("学习统计报告", stats_text)

    def _get_op_stats(self):
        """获取各运算统计"""
        return "（详细按运算统计功能即将推出）"


def main():
    app = MathTutor()


if __name__ == "__main__":
    main()
