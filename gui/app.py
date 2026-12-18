
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database.db import (
    initialize_db,
    add_task_db,
    get_all_tasks,
    update_task_status,
    update_task_title,
    delete_task_db,
    get_task_statistics
)

from features.search_task import search_task
from features.filter_task import filter_task

from utils.helpers import (
    validate_task_title,
    format_date,
    is_overdue,
    calculate_progress
)

from reports.report import (
    get_daily_report,
    get_weekly_report,
    get_monthly_report,
    get_overall_report,
    get_priority_report,
    get_category_report
)


class PlannerApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        initialize_db()

        self.title("My Daily Planner")
        self.geometry("1100x750")
        self.minsize(900, 650)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color="#F5F6FA")

        self.search_var = ctk.StringVar()
        self.filter_var = ctk.StringVar(value="All")

        self.create_header()
        self.create_statistics()
        self.create_add_task_section()
        self.create_task_toolbar()
        self.create_task_list()
        self.create_progress_section()

        self.refresh_tasks()

    # HEADER

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=30, pady=(25, 10))

        ctk.CTkLabel(
            header,
            text="My Daily Planner",
            font=("Arial", 30, "bold"),
            text_color="#252A40"
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Organize your tasks and make every day productive.",
            font=("Arial", 14),
            text_color="#777777"
        ).pack(anchor="w", pady=(5, 0))

    # STATISTICS

    def create_statistics(self):

        frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        frame.pack(fill="x", padx=30, pady=15)

        self.total_value = self.create_card(
            frame, "Total Tasks", "0", 0
        )

        self.completed_value = self.create_card(
            frame, "Completed", "0", 1
        )

        self.pending_value = self.create_card(
            frame, "Pending", "0", 2
        )

    def create_card(self, parent, title, value, column):

        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=12,
            height=100
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            sticky="ew"
        )

        parent.grid_columnconfigure(
            column,
            weight=1
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 14),
            text_color="#777777"
        ).pack(pady=(15, 3))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 26, "bold"),
            text_color="#5B5BD6"
        )

        value_label.pack(pady=(0, 12))

        return value_label

    # ADD TASK SECTION

    def create_add_task_section(self):

        section = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=12
        )

        section.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(
            section,
            text="Add New Task",
            font=("Arial", 18, "bold"),
            text_color="#252A40"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        self.task_entry = ctk.CTkEntry(
            section,
            placeholder_text="Enter your task...",
            height=40,
            font=("Arial", 14)
        )

        self.task_entry.pack(
            fill="x",
            padx=20,
            pady=5
        )

        options = ctk.CTkFrame(
            section,
            fg_color="transparent"
        )

        options.pack(fill="x", padx=20, pady=10)

        self.priority_box = ctk.CTkComboBox(
            options,
            values=["Low", "Medium", "High"],
            width=150,
            height=38
        )

        self.priority_box.set("Medium")
        self.priority_box.pack(side="left", padx=(0, 10))

        self.category_box = ctk.CTkComboBox(
            options,
            values=["General", "Study", "Work", "Personal", "Other"],
            width=150,
            height=38
        )

        self.category_box.set("General")
        self.category_box.pack(side="left", padx=10)

        self.date_entry = ctk.CTkEntry(
            options,
            placeholder_text="YYYY-MM-DD",
            width=160,
            height=38
        )

        self.date_entry.pack(side="left", padx=10)

        ctk.CTkButton(
            options,
            text="+ Add Task",
            width=130,
            height=38,
            command=self.add_task
        ).pack(side="right", padx=(10, 0))

    # TASK TOOLBAR

    def create_task_toolbar(self):

        toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        toolbar.pack(
            fill="x",
            padx=30,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            toolbar,
            text="My Tasks",
            font=("Arial", 20, "bold"),
            text_color="#252A40"
        ).pack(side="left")

        ctk.CTkButton(
            toolbar,
            text="Productivity Reports",
            width=155,
            height=35,
            fg_color="#168B75",
            hover_color="#11715F",
            command=self.open_reports
        ).pack(side="right", padx=(10, 0))

        self.filter_box = ctk.CTkComboBox(
            toolbar,
            values=["All", "Completed", "Pending"],
            variable=self.filter_var,
            width=140,
            height=35,
            command=self.apply_filters
        )

        self.filter_box.pack(side="right", padx=(10, 0))

        search_entry = ctk.CTkEntry(
            toolbar,
            textvariable=self.search_var,
            placeholder_text="Search tasks...",
            width=200,
            height=35
        )

        search_entry.pack(side="right", padx=5)

        ctk.CTkButton(
            toolbar,
            text="Search",
            width=80,
            height=35,
            command=self.apply_filters
        ).pack(side="right", padx=5)

        search_entry.bind(
            "<Return>",
            lambda event: self.apply_filters()
        )

    # TASK LIST

    def create_task_list(self):

        self.task_list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=10
        )

        self.task_list_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=5
        )

    def refresh_tasks(self):

        for widget in self.task_list_frame.winfo_children():
            widget.destroy()

        tasks = get_all_tasks()

        filtered_tasks = filter_task(
            self.filter_var.get(),
            tasks
        )

        keyword = self.search_var.get()

        if keyword.strip():
            filtered_tasks = search_task(
                keyword,
                filtered_tasks
            )

        if not filtered_tasks:

            ctk.CTkLabel(
                self.task_list_frame,
                text="No tasks found. Add a new task!",
                font=("Arial", 15),
                text_color="#888888"
            ).pack(pady=30)

        for task in filtered_tasks:
            self.create_task_card(task)

        self.update_statistics()

    def create_task_card(self, task):

        card = ctk.CTkFrame(
            self.task_list_frame,
            fg_color="white",
            corner_radius=10
        )

        card.pack(fill="x", pady=5, padx=5)

        checkbox = ctk.CTkCheckBox(
            card,
            text=task["title"],
            font=("Arial", 14, "bold"),
            command=lambda task_id=task["id"]:
                self.toggle_task(task_id)
        )

        checkbox.pack(side="left", padx=15, pady=15)

        if task["completed"]:
            checkbox.select()

        details = (
            f'{task["priority"]} Priority | '
            f'{task["category"]} | '
            f'{format_date(task["due_date"])}'
        )

        overdue = is_overdue(
            task["due_date"],
            task["completed"]
        )

        if overdue:
            details += " | OVERDUE"

        ctk.CTkLabel(
            card,
            text=details,
            font=("Arial", 11),
            text_color="#D9534F" if overdue else "#777777"
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            card,
            text="Edit",
            width=65,
            height=30,
            command=lambda current_task=task:
                self.edit_task(current_task)
        ).pack(side="right", padx=(5, 12))

        ctk.CTkButton(
            card,
            text="Delete",
            width=65,
            height=30,
            fg_color="#E05252",
            hover_color="#C43C3C",
            command=lambda task_id=task["id"]:
                self.remove_task(task_id)
        ).pack(side="right", padx=5)

    # ADD TASK

    def add_task(self):

        title = self.task_entry.get().strip()
        priority = self.priority_box.get()
        category = self.category_box.get()
        due_date = self.date_entry.get().strip()

        valid, message = validate_task_title(title)

        if not valid:
            messagebox.showwarning("Invalid Task", message)
            return

        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")

            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Please use YYYY-MM-DD format."
                )
                return

        add_task_db(
            title,
            priority,
            category,
            due_date if due_date else None
        )

        self.task_entry.delete(0, "end")
        self.date_entry.delete(0, "end")

        self.priority_box.set("Medium")
        self.category_box.set("General")

        self.search_var.set("")
        self.filter_var.set("All")

        self.refresh_tasks()

    # COMPLETE TASK

    def toggle_task(self, task_id):

        tasks = get_all_tasks()

        for task in tasks:

            if task["id"] == task_id:

                new_status = not bool(task["completed"])

                update_task_status(
                    task_id,
                    new_status
                )

                break

        self.refresh_tasks()

    # EDIT TASK

    def edit_task(self, task):

        dialog = ctk.CTkInputDialog(
            text="Enter the updated task title:",
            title="Edit Task"
        )

        new_title = dialog.get_input()

        if new_title is None:
            return

        valid, message = validate_task_title(new_title)

        if not valid:
            messagebox.showwarning("Invalid Task", message)
            return

        update_task_title(
            task["id"],
            new_title.strip()
        )

        self.refresh_tasks()

    # DELETE TASK

    def remove_task(self, task_id):

        confirm = messagebox.askyesno(
            "Delete Task",
            "Are you sure you want to delete this task?"
        )

        if not confirm:
            return

        delete_task_db(task_id)

        self.refresh_tasks()

    # SEARCH AND FILTER

    def apply_filters(self, choice=None):

        self.refresh_tasks()

    # UPDATE STATISTICS

    def update_statistics(self):

        stats = get_task_statistics()

        total = stats["total"] or 0
        completed = stats["completed"] or 0
        pending = stats["pending"] or 0

        self.total_value.configure(text=str(total))
        self.completed_value.configure(text=str(completed))
        self.pending_value.configure(text=str(pending))

        percentage = calculate_progress(
            total,
            completed
        )

        self.progress_bar.set(percentage / 100)

        self.progress_label.configure(
            text=f"{percentage}% Completed"
        )

    # PROGRESS SECTION

    def create_progress_section(self):

        section = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=10
        )

        section.pack(
            fill="x",
            padx=30,
            pady=(5, 20)
        )

        self.progress_label = ctk.CTkLabel(
            section,
            text="0% Completed",
            font=("Arial", 14, "bold"),
            text_color="#252A40"
        )

        self.progress_label.pack(
            anchor="w",
            padx=20,
            pady=(12, 5)
        )

        self.progress_bar = ctk.CTkProgressBar(
            section,
            height=12,
            progress_color="#5B5BD6"
        )

        self.progress_bar.pack(
            fill="x",
            padx=20,
            pady=(5, 15)
        )

        self.progress_bar.set(0)

    # PRODUCTIVITY REPORTS

    def open_reports(self):

        window = ctk.CTkToplevel(self)

        window.title("Productivity Dashboard")
        window.geometry("1050x750")
        window.minsize(850, 650)

        window.transient(self)
        window.grab_set()

        window.configure(fg_color="#F5F6FA")

        # HEADER

        ctk.CTkLabel(
            window,
            text="Productivity Dashboard",
            font=("Arial", 28, "bold"),
            text_color="#252A40"
        ).pack(pady=(20, 3))

        ctk.CTkLabel(
            window,
            text="Track your productivity and task performance",
            font=("Arial", 13),
            text_color="#777777"
        ).pack(pady=(0, 12))

        # REPORT BUTTONS

        button_frame = ctk.CTkFrame(
            window,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x",
            padx=25,
            pady=8
        )

        # STATISTICS CARDS

        stats_frame = ctk.CTkFrame(
            window,
            fg_color="transparent"
        )

        stats_frame.pack(
            fill="x",
            padx=20,
            pady=8
        )

        stat_labels = {}

        stat_names = [
            "Total Tasks",
            "Completed",
            "Pending",
            "Productivity"
        ]

        for i, name in enumerate(stat_names):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color="white",
                corner_radius=12
            )

            card.grid(
                row=0,
                column=i,
                padx=7,
                sticky="ew"
            )

            stats_frame.grid_columnconfigure(
                i,
                weight=1
            )

            ctk.CTkLabel(
                card,
                text=name,
                font=("Arial", 13),
                text_color="#777777"
            ).pack(pady=(12, 3))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 24, "bold"),
                text_color="#5B5BD6"
            )

            value.pack(pady=(0, 12))

            stat_labels[name] = value

        # CHART CONTAINER

        chart_frame = ctk.CTkFrame(
            window,
            fg_color="white",
            corner_radius=15
        )

        chart_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=12
        )

        # MATPLOTLIB FIGURE

        figure = Figure(
            figsize=(10, 6),
            dpi=100,
            facecolor="white"
        )

        pie_ax = figure.add_subplot(221)
        priority_ax = figure.add_subplot(222)
        category_ax = figure.add_subplot(212)

        canvas = FigureCanvasTkAgg(
            figure,
            master=chart_frame
        )

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # DISPLAY REPORT

        def display_report(report_type):

            if report_type == "Daily":
                report = get_daily_report()

            elif report_type == "Weekly":
                report = get_weekly_report()

            elif report_type == "Monthly":
                report = get_monthly_report()

            else:
                report = get_overall_report()

            total = report["total"]
            completed = report["completed"]
            pending = report["pending"]
            productivity = report["productivity"]

            # UPDATE STATISTICS

            stat_labels["Total Tasks"].configure(
                text=str(total)
            )

            stat_labels["Completed"].configure(
                text=str(completed)
            )

            stat_labels["Pending"].configure(
                text=str(pending)
            )

            stat_labels["Productivity"].configure(
                text=f"{productivity}%"
            )

            # GET CHART DATA

            priority_data = get_priority_report()
            category_data = get_category_report()

            # CLEAR OLD CHARTS

            pie_ax.clear()
            priority_ax.clear()
            category_ax.clear()

            # PIE CHART

            pie_ax.set_title(
                "Completed vs Pending",
                fontsize=14,
                fontweight="bold",
                pad=15
            )

            if total > 0:

                pie_ax.pie(
                    [completed, pending],
                    labels=["Completed", "Pending"],
                    autopct="%1.1f%%",
                    startangle=90,
                    wedgeprops={
                        "edgecolor": "white",
                        "linewidth": 2
                    }
                )

            else:

                pie_ax.text(
                    0.5,
                    0.5,
                    "No tasks available",
                    ha="center",
                    va="center"
                )

            # PRIORITY BAR CHART

            priority_ax.set_title(
                "Priority-wise Tasks",
                fontsize=14,
                fontweight="bold",
                pad=15
            )

            priorities = list(priority_data.keys())
            priority_counts = list(priority_data.values())

            bars = priority_ax.bar(
                priorities,
                priority_counts
            )

            priority_ax.set_ylabel("Number of Tasks")

            priority_ax.set_ylim(
                0,
                max(priority_counts, default=0) + 2
            )

            priority_ax.bar_label(
                bars,
                padding=3
            )

            priority_ax.grid(
                axis="y",
                alpha=0.2
            )

            priority_ax.set_axisbelow(True)

            # CATEGORY BAR CHART

            category_ax.set_title(
                "Category-wise Tasks",
                fontsize=14,
                fontweight="bold",
                pad=15
            )

            categories = list(category_data.keys())
            category_counts = list(category_data.values())

            if categories:

                bars = category_ax.bar(
                    categories,
                    category_counts
                )

                category_ax.set_ylabel("Number of Tasks")

                category_ax.set_ylim(
                    0,
                    max(category_counts) + 2
                )

                category_ax.bar_label(
                    bars,
                    padding=3
                )

                category_ax.grid(
                    axis="y",
                    alpha=0.2
                )

                category_ax.set_axisbelow(True)

            else:

                category_ax.text(
                    0.5,
                    0.5,
                    "No category data available",
                    ha="center",
                    va="center"
                )

            figure.tight_layout(pad=3)

            canvas.draw_idle()

        # PERIOD BUTTONS

        for report_type in [
            "Daily",
            "Weekly",
            "Monthly",
            "Overall"
        ]:

            ctk.CTkButton(
                button_frame,
                text=report_type,
                width=130,
                height=38,
                command=lambda r=report_type:
                    display_report(r)
            ).pack(side="left", padx=5)

        # DEFAULT REPORT

        display_report("Overall")
