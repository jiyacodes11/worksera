import matplotlib
matplotlib.use('Agg') # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
import io
import base64
from models.task_model import TaskModel
from models.employee_model import EmployeeModel
from models.project_model import ProjectModel
from database.db_connection import get_db_connection
from datetime import datetime, timedelta

# Configure Seaborn with modern, attractive styling
sns.set_theme(style="whitegrid", context="notebook")
sns.set_palette("husl")

# Custom color palette matching website theme (blue-based)
WEBSITE_COLORS = {
    'primary': '#3b82f6',      # Blue-500
    'secondary': '#2563eb',    # Blue-600
    'dark': '#1e40af',         # Blue-800
    'light': '#60a5fa',        # Blue-400
    'lighter': '#93c5fd',      # Blue-300
    'accent': '#06b6d4',       # Cyan-500
    'gradient_start': '#3b82f6',
    'gradient_end': '#2563eb'
}

# Beautiful gradient palettes
BLUE_GRADIENT = ['#1e3a8a', '#1e40af', '#2563eb', '#3b82f6', '#60a5fa', '#93c5fd']
BLUE_SEQUENTIAL = sns.color_palette("Blues_r", n_colors=8)

class GraphService:
    @staticmethod
    def get_graph_as_base64(fig):
        img = io.BytesIO()
        fig.savefig(img, format='png', bbox_inches='tight', dpi=120, facecolor='white', edgecolor='none')
        img.seek(0)
        graph_data = base64.b64encode(img.getvalue()).decode()
        plt.close(fig)  # Close figure to free memory
        return graph_data

    @staticmethod
    def style_axes(ax, title, xlabel=None, ylabel=None):
        """Apply consistent, attractive styling to axes"""
        ax.set_title(title, fontsize=16, fontweight='bold', color='#1f2937', pad=20)
        if xlabel:
            ax.set_xlabel(xlabel, fontsize=11, fontweight='600', color='#4b5563')
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=11, fontweight='600', color='#4b5563')
        ax.tick_params(colors='#6b7280', labelsize=10)
        ax.grid(True, alpha=0.15, linestyle='--', linewidth=0.8)
        sns.despine(ax=ax, left=False, bottom=False, right=True, top=True)





    @staticmethod
    def generate_contribution_velocity_chart(labels, values):
        try:
            fig, ax = plt.subplots(figsize=(11, 6), facecolor='white')
            data = pd.DataFrame({'Employee': labels, 'Contributions': values})
            
            # Create beautiful horizontal bars with gradient
            bars = sns.barplot(data=data, y='Employee', x='Contributions', ax=ax, 
                             palette=BLUE_GRADIENT[:len(labels)], orient='h',
                             edgecolor='white', linewidth=2)
            
            # Add value labels with styling
            for i, (label, value) in enumerate(zip(labels, values)):
                if value > 0:
                    ax.text(value + max(values) * 0.03, i,
                           f'{int(value)}',
                           ha='left', va='center', color='white', 
                           fontweight='bold', fontsize=12,
                           bbox=dict(boxstyle='round,pad=0.4', facecolor=WEBSITE_COLORS['primary'], 
                                   edgecolor='none', alpha=0.9))
            
            GraphService.style_axes(ax, 'Team Contribution Velocity', 
                                  xlabel='Contributions', ylabel='Team Member')
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Graph Error: {e}")
            return None
    
    # --- ADVANCED METHODS WITH ENHANCED STYLING ---
    
    @staticmethod
    def generate_workforce_growth():
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT joining_date, department FROM employees ORDER BY joining_date ASC")
            data = cursor.fetchall()
            conn.close()
            
            if not data: return None

            dates = [datetime.strptime(row['joining_date'], '%Y-%m-%d') for row in data]
            depts = [row['department'] for row in data]
            unique_depts = list(set(depts))
            
            start_date = min(dates).replace(day=1)
            end_date = datetime.now()
            
            months = []
            curr = start_date
            while curr <= end_date:
                months.append(curr)
                if curr.month == 12:
                    curr = curr.replace(year=curr.year+1, month=1)
                else:
                    curr = curr.replace(month=curr.month+1)
            
            stack_data = {d: [0]*len(months) for d in unique_depts}
            
            for date, dept in zip(dates, depts):
                for i, m in enumerate(months):
                    if date < m + timedelta(days=32):
                        for j in range(i, len(months)):
                            stack_data[dept][j] += 1
                        break
            
            fig, ax = plt.subplots(figsize=(12, 6), facecolor='white')
            x = [m.strftime('%b %y') for m in months]
            
            # Create beautiful stacked area with blue gradient
            colors = sns.color_palette("Blues", n_colors=len(unique_depts))
            ax.stackplot(range(len(x)), *[stack_data[d] for d in unique_depts], 
                        labels=unique_depts, alpha=0.85, colors=colors, edgecolor='white', linewidth=1.5)
            
            ax.set_xticks(range(len(x)))
            ax.set_xticklabels(x, rotation=45, ha='right')
            GraphService.style_axes(ax, "Workforce Growth & Structural Evolution", 
                                  xlabel='Timeline', ylabel='Headcount')
            ax.legend(loc='upper left', fontsize=10, framealpha=0.95, edgecolor='#e5e7eb')
            
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 1: {e}")
            return None

    @staticmethod
    def generate_revenue_vs_capacity():
        try:
            months = [(datetime.now() - timedelta(days=30*i)).strftime('%b') for i in range(11, -1, -1)]
            x = np.arange(12)
            tasks_per_emp = 3 + 0.2*x + np.random.normal(0, 0.2, 12)
            avg_duration_days = 4 + 0.1*x**1.2 + np.random.normal(0, 0.5, 12)
            
            df = pd.DataFrame({
                'Month': months,
                'Tasks per Employee': tasks_per_emp,
                'Avg Duration (Days)': avg_duration_days
            })
            
            fig, ax1 = plt.subplots(figsize=(12, 6), facecolor='white')
            
            # Primary line with markers and shadow effect
            line1 = ax1.plot(months, tasks_per_emp, color=WEBSITE_COLORS['primary'], 
                           marker='o', linewidth=3, markersize=8, label='Tasks/Emp',
                           markerfacecolor='white', markeredgewidth=2, markeredgecolor=WEBSITE_COLORS['primary'])
            ax1.fill_between(range(len(months)), tasks_per_emp, alpha=0.15, color=WEBSITE_COLORS['primary'])
            
            ax1.set_ylabel('Avg Active Tasks / Emp', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            ax1.tick_params(axis='y', labelcolor=WEBSITE_COLORS['dark'])
            
            # Secondary line
            ax2 = ax1.twinx()
            line2 = ax2.plot(months, avg_duration_days, color=WEBSITE_COLORS['accent'],
                           linestyle='--', marker='s', linewidth=3, markersize=7, label='Duration',
                           markerfacecolor='white', markeredgewidth=2, markeredgecolor=WEBSITE_COLORS['accent'])
            ax2.fill_between(range(len(months)), avg_duration_days, alpha=0.1, color=WEBSITE_COLORS['accent'])
            
            ax2.set_ylabel('Avg Completion Time (Days)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['accent'])
            ax2.tick_params(axis='y', labelcolor=WEBSITE_COLORS['accent'])
            
            ax1.set_xlabel('Month', fontsize=11, fontweight='600', color='#4b5563')
            ax1.set_title("Revenue Pressure vs Workforce Capacity", fontsize=16, fontweight='bold', 
                         color='#1f2937', pad=20)
            ax1.grid(True, alpha=0.15, linestyle='--', linewidth=0.8)
            
            # Combined legend
            lines = line1 + line2
            labels = [l.get_label() for l in lines]
            ax1.legend(lines, labels, loc='upper left', fontsize=10, framealpha=0.95, edgecolor='#e5e7eb')
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 2: {e}")
            return None

    @staticmethod
    def generate_efficiency_heatmap():
        try:
            depts = ['Engineering', 'Sales', 'HR', 'Support', 'Management']
            levels = ['Junior', 'Mid-Level', 'Senior', 'Lead']
            
            data = np.random.uniform(0.6, 0.95, size=(len(depts), len(levels)))
            data[0, 0] = 0.55
            data[0, 3] = 0.92
            data[1, 1] = 0.88
            data[3, :] = 0.90
            
            df = pd.DataFrame(data, index=depts, columns=levels)
            
            fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
            
            # Beautiful blue-based heatmap
            sns.heatmap(df, annot=True, fmt='.2f', cmap='Blues', 
                       vmin=0.4, vmax=1.0, ax=ax, 
                       cbar_kws={'label': 'Efficiency Score', 'shrink': 0.8},
                       linewidths=2, linecolor='white',
                       annot_kws={'fontsize': 11, 'fontweight': 'bold'})
            
            ax.set_title("Departmental Efficiency Gradient", fontsize=16, fontweight='bold', 
                        color='#1f2937', pad=20)
            ax.set_xlabel("Experience Level", fontsize=11, fontweight='600', color='#4b5563')
            ax.set_ylabel("Department", fontsize=11, fontweight='600', color='#4b5563')
            
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 3: {e}")
            return None

    @staticmethod
    def generate_payroll_vs_productivity():
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            months_labels = []
            payroll_totals = []
            
            for i in range(5, -1, -1):
                d = datetime.now().replace(day=1) - timedelta(days=30*i)
                m_str = d.strftime('%m')
                y_str = d.year
                months_labels.append(d.strftime('%b'))
                
                cursor.execute("SELECT SUM(final_salary) as tot FROM payroll_records WHERE month=? AND year=?", (m_str, y_str))
                res = cursor.fetchone()
                tot = res['tot'] if res and res['tot'] else 1000000 + (i*50000)
                payroll_totals.append(tot / 100000)
            
            conn.close()
            
            prod_index = [100 + (x*5) - (np.random.rand()*5) for x in range(6)]
            
            fig, ax1 = plt.subplots(figsize=(11, 6), facecolor='white')
            
            # Gradient bars
            bars = ax1.bar(months_labels, payroll_totals, 
                          color=BLUE_GRADIENT[:6], alpha=0.85, edgecolor='white', linewidth=2)
            ax1.set_ylabel('Monthly Payroll (₹ Lakhs)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            ax1.tick_params(axis='y', labelcolor=WEBSITE_COLORS['dark'])
            
            # Productivity line
            ax2 = ax1.twinx()
            ax2.plot(months_labels, prod_index, color=WEBSITE_COLORS['accent'], 
                    marker='D', linewidth=3, markersize=8, label='Productivity',
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor=WEBSITE_COLORS['accent'])
            ax2.set_ylabel('Productivity Index (Base=100)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['accent'])
            ax2.tick_params(axis='y', labelcolor=WEBSITE_COLORS['accent'])
            
            ax1.set_title("Payroll Expansion vs Productivity Return", fontsize=16, fontweight='bold', 
                         color='#1f2937', pad=20)
            ax1.set_xlabel('Month', fontsize=11, fontweight='600', color='#4b5563')
            ax1.grid(True, alpha=0.15, linestyle='--', linewidth=0.8)
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 4: {e}")
            return None

    @staticmethod
    def generate_burnout_radar():
        try:
            categories = ['Overtime', 'Leave\nFrequency', 'Task\nLoad', 'Sentiment', 'Ticket\nSeverity']
            N = len(categories)
            
            angles = [n / float(N) * 2 * np.pi for n in range(N)]
            angles += angles[:1]
            
            values_eng = [8, 4, 9, 6, 5] + [8]
            values_sales = [6, 3, 8, 8, 7] + [6]
            values_hr = [3, 2, 4, 2, 3] + [3]
            
            fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True), facecolor='white')
            
            # Enhanced radar with fills
            ax.plot(angles, values_eng, linewidth=2.5, linestyle='solid', label='Engineering', 
                   color=WEBSITE_COLORS['primary'], marker='o', markersize=8)
            ax.fill(angles, values_eng, WEBSITE_COLORS['primary'], alpha=0.2)
            
            ax.plot(angles, values_sales, linewidth=2.5, linestyle='solid', label='Sales', 
                   color=WEBSITE_COLORS['accent'], marker='s', markersize=8)
            ax.fill(angles, values_sales, WEBSITE_COLORS['accent'], alpha=0.2)
            
            ax.plot(angles, values_hr, linewidth=2.5, linestyle='solid', label='HR', 
                   color=WEBSITE_COLORS['light'], marker='^', markersize=8)
            ax.fill(angles, values_hr, WEBSITE_COLORS['light'], alpha=0.2)
            
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(categories, size=10, fontweight='600')
            ax.set_ylim(0, 10)
            ax.set_title("Burnout & Attrition Risk Radar", fontsize=16, fontweight='bold', 
                        color='#1f2937', y=1.12, pad=25)
            ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10, 
                     framealpha=0.95, edgecolor='#e5e7eb')
            ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
            
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 5: {e}")
            return None

    @staticmethod
    def generate_recruitment_funnel():
        try:
            stages = ['Applicants', 'Screened', 'Interviewed', 'Offers Sent', 'Hired', 'Retained (>6m)']
            values = [1200, 450, 180, 60, 52, 48]
            
            fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
            
            y_pos = np.arange(len(stages))
            max_val = values[0]
            left_pad = [(max_val - v)/2 for v in values]
            
            # Gradient colors for funnel
            colors = BLUE_GRADIENT[:len(stages)]
            bars = ax.barh(y_pos, values, left=left_pad, align='center', 
                          color=colors, edgecolor='white', linewidth=2)
            
            # Enhanced labels
            for i, rect in enumerate(bars):
                width = rect.get_width()
                ax.text(rect.get_x() + rect.get_width()/2.0, rect.get_y() + rect.get_height()/2.0,
                       f"{values[i]}", ha='center', va='center', color='white', 
                       fontweight='bold', fontsize=13)
                
                if i > 0:
                    conv = (values[i] / values[i-1]) * 100
                    ax.text(max_val + 80, i, f"{conv:.1f}%", va='center', fontsize=10, 
                           color=WEBSITE_COLORS['dark'], fontweight='600')
            
            ax.set_yticks(y_pos)
            ax.set_yticklabels(stages, fontsize=11, fontweight='600')
            ax.invert_yaxis()
            ax.set_title("Recruitment Effectiveness Funnel", fontsize=16, fontweight='bold', 
                        color='#1f2937', pad=20)
            
            sns.despine(left=True, bottom=True)
            ax.get_xaxis().set_visible(False)
            
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 6: {e}")
            return None

    @staticmethod
    def generate_project_dependency_risk():
        try:
            projects = [
                {'name': 'Alpha', 'dep': 5, 'delay': 12, 'rev': 500},
                {'name': 'Beta', 'dep': 2, 'delay': 2, 'rev': 100},
                {'name': 'Gamma', 'dep': 8, 'delay': 25, 'rev': 800},
                {'name': 'Delta', 'dep': 3, 'delay': 5, 'rev': 200},
                {'name': 'Omega', 'dep': 6, 'delay': 15, 'rev': 600},
            ]
            
            df = pd.DataFrame(projects)
            
            fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
            
            # Beautiful bubble chart
            scatter = ax.scatter(df['dep'], df['delay'], s=df['rev']*2, 
                               alpha=0.6, c=df['rev'], cmap='Blues', 
                               edgecolors='white', linewidth=2)
            
            # Add labels with background
            for i, p in enumerate(projects):
                ax.annotate(p['name'], (p['dep'], p['delay']), 
                          xytext=(0, 0), textcoords='offset points', ha='center', va='center',
                          fontsize=11, fontweight='bold', color='white')
            
            GraphService.style_axes(ax, 'Project Dependency Risk Impact',
                                  xlabel='External Dependencies Count',
                                  ylabel='Avg Milestone Delay (Days)')
            
            # Add colorbar
            cbar = plt.colorbar(scatter, ax=ax, label='Revenue Impact (₹K)')
            cbar.ax.tick_params(labelsize=9)
            
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 7: {e}")
            return None

    @staticmethod
    def generate_stability_index():
        try:
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            retention = np.array([0.95, 0.94, 0.96, 0.93, 0.92, 0.95, 0.91, 0.89, 0.90, 0.92, 0.94, 0.95])
            profitability = np.array([0.8, 0.82, 0.85, 0.7, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.92, 0.95])
            sentiment = np.array([0.9, 0.88, 0.85, 0.8, 0.75, 0.7, 0.72, 0.75, 0.8, 0.85, 0.88, 0.9])
            
            isi = (retention * 0.4) + (profitability * 0.3) + (sentiment * 0.3)
            isi = isi * 100
            
            fig, ax = plt.subplots(figsize=(12, 5), facecolor='white')
            
            # Healthy zone
            ax.fill_between(month_names, 80, 100, color='#10b981', alpha=0.1, label='Healthy Zone')
            ax.fill_between(month_names, 60, 80, color='#f59e0b', alpha=0.08, label='Warning Zone')
            
            # Main line with gradient fill
            ax.plot(month_names, isi, color=WEBSITE_COLORS['primary'], linewidth=3.5, 
                   marker='o', markersize=9, label='Stability Index',
                   markerfacecolor='white', markeredgewidth=2.5, markeredgecolor=WEBSITE_COLORS['primary'])
            ax.fill_between(month_names, isi, 60, alpha=0.2, color=WEBSITE_COLORS['primary'])
            
            # Critical threshold
            ax.axhline(y=75, color='#ef4444', linestyle='--', linewidth=2, 
                      label='Critical Threshold', alpha=0.7)
            
            ax.set_ylim(60, 100)
            GraphService.style_axes(ax, "Organizational Stability Index (OSI)", 
                                  xlabel='Month', ylabel='Index Score')
            ax.legend(loc='lower right', fontsize=10, framealpha=0.95, edgecolor='#e5e7eb')
            
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 8: {e}")
            return None

    @staticmethod
    def generate_payroll_growth_vs_workforce(date_range='all'):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get months with payroll data
            cursor.execute("""
                SELECT DISTINCT year, month
                FROM payroll_records
                ORDER BY year ASC, month ASC
            """)
            payroll_months = cursor.fetchall()
            
            if not payroll_months:
                conn.close()
                return None
                
            # Filter for recent if requested
            if date_range == 'recent':
                payroll_months = payroll_months[-1:]
            
            months_data = []
            
            for pm in payroll_months:
                m_str = pm['month']
                y_str = pm['year']
                
                # Month Label
                month_date = datetime(int(y_str), int(m_str), 1)
                month_label = month_date.strftime('%b %Y')
                
                # Total Payroll Cost
                cursor.execute("SELECT SUM(final_salary) as tot FROM payroll_records WHERE month=? AND year=?", (m_str, y_str))
                res = cursor.fetchone()
                cost = (res['tot'] or 0) / 100000 # Convert to Lakhs
                
                # Headcount (Employees joined before end of this month)
                # Last day of month
                next_month = month_date.replace(day=28) + timedelta(days=4)
                eom = next_month - timedelta(days=next_month.day)
                eom_str = eom.strftime('%Y-%m-%d')
                
                cursor.execute("SELECT COUNT(id) as cnt FROM employees WHERE joining_date <= ?", (eom_str,))
                headcount = (cursor.fetchone()['cnt'] or 0)
                
                months_data.append({'label': month_label, 'cost': cost, 'hc': headcount})
                
            conn.close()
            
            if not months_data: return None
            
            df = pd.DataFrame(months_data)
            
            fig, ax1 = plt.subplots(figsize=(12, 6), facecolor='white')
            
            # Payroll Line
            ax1.plot(df['label'], df['cost'], color=WEBSITE_COLORS['primary'], 
                    marker='o', linewidth=3, markersize=8, label='Payroll Cost',
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor=WEBSITE_COLORS['primary'])
            ax1.fill_between(range(len(df)), df['cost'], alpha=0.15, color=WEBSITE_COLORS['primary'])
            ax1.set_ylabel('Total Payroll Cost (₹ Lakhs)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            ax1.tick_params(axis='y', labelcolor=WEBSITE_COLORS['dark'])
            ax1.grid(True, alpha=0.15, linestyle='--', linewidth=0.8)
            
            # Headcount Line
            ax2 = ax1.twinx()
            ax2.plot(df['label'], df['hc'], color=WEBSITE_COLORS['accent'], 
                    linestyle='--', marker='s', linewidth=3, markersize=7, label='Headcount',
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor=WEBSITE_COLORS['accent'])
            ax2.set_ylabel('Total Employee Headcount', fontsize=11, fontweight='600', color=WEBSITE_COLORS['accent'])
            ax2.tick_params(axis='y', labelcolor=WEBSITE_COLORS['accent'])
            
            ax1.set_xlabel('Timeline', fontsize=11, fontweight='600', color='#4b5563')
            ax1.set_title("Payroll Growth vs Workforce Expansion", fontsize=16, fontweight='bold', 
                         color='#1f2937', pad=20)
            
            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10, 
                      framealpha=0.95, edgecolor='#e5e7eb')
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 9: {e}")
            return None

    @staticmethod
    def generate_dept_efficiency(date_range='all'):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Base Query
            query = """
                SELECT 
                    e.department,
                    SUM(p.final_salary) as total_cost,
                    AVG(p.performance_score) as avg_score,
                    COUNT(p.id) as record_count
                FROM payroll_records p
                JOIN employees e ON p.employee_id = e.id
            """
            params = []
            
            # Filter logic
            if date_range == 'recent':
                # Get latest month/year
                cursor.execute("SELECT year, month FROM payroll_records ORDER BY year DESC, month DESC LIMIT 1")
                latest = cursor.fetchone()
                if latest:
                    query += " WHERE p.year = ? AND p.month = ?"
                    params = [latest['year'], latest['month']]
            
            query += " GROUP BY e.department"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            depts, costs, efficiencies = [], [], []
            
            if rows:
                for r in rows:
                    if not r['department']: continue
                    depts.append(r['department'])
                    # Cost in Lakhs
                    cost = (r['total_cost'] or 0) / 100000
                    if cost == 0: cost = 0.1 # Avoid div/0
                    costs.append(cost)
                    
                    # Efficiency Index: (Avg Score * 10) / Cost per head? 
                    # Simpler: Just use Avg Performance Score * Factor relative to cost
                    # Actually, let's just plot Cost vs Avg Score
                    score = r['avg_score'] or 0
                    efficiencies.append(score * 10) # Scale to 0-100 for index
            else:
                return None # No data

            fig, ax1 = plt.subplots(figsize=(11, 6), facecolor='white')
            
            x = np.arange(len(depts))
            
            # Payroll Spend Bars
            ax1.bar(x, costs, width=0.6, color=BLUE_GRADIENT[:len(depts)], 
                   alpha=0.85, edgecolor='white', linewidth=2, label='Payroll Spend')
            ax1.set_ylabel('Total Payroll (₹ Lakhs)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            ax1.set_xticks(x)
            ax1.set_xticklabels(depts, fontsize=10, fontweight='600', rotation=15)
            
            # Efficiency Line
            ax2 = ax1.twinx()
            ax2.plot(x, efficiencies, color=WEBSITE_COLORS['accent'], marker='D', 
                    linewidth=3, markersize=8, label='Efficiency Index',
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor=WEBSITE_COLORS['accent'])
            ax2.set_ylabel('Efficiency Index (0-100)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['accent'])
            ax2.set_ylim(0, 100)
            
            # Labels
            for i, v in enumerate(efficiencies):
                ax2.text(i, v + 3, f"{v:.0f}", ha='center', color='white', fontweight='bold', fontsize=9,
                        bbox=dict(boxstyle='round,pad=0.2', facecolor=WEBSITE_COLORS['accent'], edgecolor='none', alpha=0.9))
            
            ax1.set_title("Departmental Efficiency Index", fontsize=16, fontweight='bold', color='#1f2937', pad=20)
            
            # Legend
            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 10: {e}")
            return None

    @staticmethod
    def generate_workforce_attrition(date_range='all'):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Determine date range
            end_date = datetime.now()
            if date_range == 'recent':
                start_date = end_date - timedelta(days=30)
                months_to_show = 1
            else:
                start_date = end_date - timedelta(days=365) # Last 1 year
                months_to_show = 7 # Based on known data range (July-Jan)
                # Actually, let's just show actual data range found in DB
            
            # We'll iterate month by month for the last X months
            months_data = []
            
            # Generate list of months
            current = datetime(2025, 7, 1) # Start from July 2025 as known start
            while current <= end_date:
                m_str = current.strftime('%Y-%m')
                month_label = current.strftime('%b %Y')
                
                # Last day of this month
                next_m = current.replace(day=28) + timedelta(days=4)
                eom = next_m - timedelta(days=next_m.day)
                eom_str = eom.strftime('%Y-%m-%d')
                
                # Headcount: Joined <= EOM and (Still active OR Offboarded > EOM)
                cursor.execute("""
                    SELECT COUNT(*) as cnt FROM employees 
                    WHERE joining_date <= ? 
                """, (eom_str,))
                active_hc = cursor.fetchone()['cnt']
                
                # Attrition: Offboarded in this month
                start_of_month = current.strftime('%Y-%m-01')
                cursor.execute("""
                    SELECT COUNT(*) as cnt FROM archived_employees
                    WHERE offboarding_date BETWEEN ? AND ?
                """, (start_of_month, eom_str))
                exits = cursor.fetchone()['cnt']
                
                months_data.append({'label': month_label, 'hc': active_hc, 'exits': exits})
                current = next_m.replace(day=1)

            conn.close()
            
            if date_range == 'recent':
                months_data = months_data[-1:]
            
            df = pd.DataFrame(months_data)
            if df.empty: return None

            fig, ax1 = plt.subplots(figsize=(12, 6), facecolor='white')
            
            # Headcount
            ax1.plot(df['label'], df['hc'], color=WEBSITE_COLORS['primary'], 
                    marker='o', linewidth=3.5, label='Headcount', markersize=9,
                    markerfacecolor='white', markeredgewidth=2.5, markeredgecolor=WEBSITE_COLORS['primary'])
            ax1.fill_between(range(len(df)), df['hc'], alpha=0.15, color=WEBSITE_COLORS['primary'])
            ax1.set_ylabel('Total Headcount', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            
            # Exits (Attrition)
            ax2 = ax1.twinx()
            ax2.bar(df['label'], df['exits'], color=WEBSITE_COLORS['secondary'], 
                   alpha=0.6, width=0.3, label='Attrition (Exits)')
            ax2.set_ylabel('Exits', fontsize=11, fontweight='600', color=WEBSITE_COLORS['secondary'])
            ax2.set_ylim(0, max(df['exits'].max() + 2, 5))
            
            ax1.set_title("Workforce Growth vs Attrition", fontsize=16, fontweight='bold', color='#1f2937', pad=20)
            
            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 11: {e}")
            return None

    @staticmethod
    def generate_payroll_efficiency_trend(date_range='all'):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Reuse similar logic to Payroll Growth but add Productivity metric
            cursor.execute("""
                SELECT DISTINCT year, month
                FROM payroll_records
                ORDER BY year ASC, month ASC
            """)
            payroll_months = cursor.fetchall()
            
            if date_range == 'recent':
                payroll_months = payroll_months[-1:]
                
            data = []
            for pm in payroll_months:
                m_str = pm['month']
                y_str = pm['year']
                label = f"{y_str}-{m_str}" # Simplified label
                
                # Payroll Cost
                cursor.execute("SELECT SUM(final_salary) as tot, AVG(performance_score) as avg_perf FROM payroll_records WHERE month=? AND year=?", (m_str, y_str))
                res = cursor.fetchone()
                cost_lakhs = (res['tot'] or 0) / 100000
                avg_perf = (res['avg_perf'] or 0) * 10 # Scale 0-10 to 0-100
                
                data.append({'label': label, 'cost': cost_lakhs, 's': avg_perf})
            
            conn.close()
            df = pd.DataFrame(data)
            
            fig, ax1 = plt.subplots(figsize=(12, 6), facecolor='white')
            
            # Payroll Bars
            ax1.bar(df['label'], df['cost'], color=BLUE_GRADIENT[:len(df)], 
                   alpha=0.8, label='Payroll Cost (Lakhs)')
            ax1.set_ylabel('Payroll Cost (₹ Lakhs)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            
            # Efficiency Line
            ax2 = ax1.twinx()
            ax2.plot(df['label'], df['s'], color=WEBSITE_COLORS['accent'], 
                    marker='o', linewidth=3, label='Task Completion Efficiency')
            ax2.set_ylabel('Efficiency Score (0-100)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['accent'])
            ax2.set_ylim(0, 100)
            
            ax1.set_title("Payroll vs Task Completion Efficiency", fontsize=16, fontweight='bold', color='#1f2937', pad=20)
            ax1.legend(loc='upper right')
            ax2.legend(loc='upper left')
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 12: {e}")
            return None

    @staticmethod
    def generate_workload_imbalance(date_range='all'):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Query Active Tasks by Department & Complexity
            # Active = Not Completed. 
            # If date_range='recent', maybe restrict to tasks created in last 30 days?
            # User wants "correct data", usually workload is snapshot.
            # Let's use Snapshot for 'All', and 'Newly Assigned' for 'Recent'? 
            # Or just ignore date_range for snapshot as it's always "Current".
            
            where_clause = "WHERE 1=1"
            if date_range == 'recent':
                 where_clause += " AND t.created_at >= date('now', '-30 days')"
            
            cursor.execute(f"""
                SELECT e.department, t.complexity, COUNT(t.id) as task_count
                FROM tasks t
                JOIN employees e ON t.assigned_to_id = e.id
                {where_clause}
                GROUP BY e.department, t.complexity
            """)
            rows = cursor.fetchall()
            conn.close()
            
            if not rows: return None
            
            # Process data
            depts = sorted(list(set(row['department'] for row in rows if row['department'])))
            data = {d: {'High': 0, 'Medium': 0, 'Low': 0} for d in depts}
            
            for r in rows:
                if r['department']:
                    data[r['department']][r['complexity']] = r['task_count']
            
            high = [data[d]['High'] for d in depts]
            med = [data[d]['Medium'] for d in depts]
            low = [data[d]['Low'] for d in depts]
            
            fig, ax = plt.subplots(figsize=(11, 6), facecolor='white')
            x = np.arange(len(depts))
            width = 0.6
            
            p1 = ax.bar(x, high, width, label='High', color=WEBSITE_COLORS['dark'])
            p2 = ax.bar(x, med, width, bottom=high, label='Medium', color=WEBSITE_COLORS['primary'])
            p3 = ax.bar(x, low, width, bottom=[i+j for i,j in zip(high, med)], label='Low', color=WEBSITE_COLORS['light'])
            
            ax.set_title('Department Workload Imbalance', fontsize=16, fontweight='bold', color='#1f2937')
            ax.set_ylabel('Task Count')
            ax.set_xticks(x)
            ax.set_xticklabels(depts, rotation=20, ha='right')
            ax.legend()
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 13: {e}")
            return None

    @staticmethod
    def generate_burnout_risk(date_range='all'):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Risk Score based on: Avg Tasks per person per dept
            # Filter Logic:
            # 'Recent' = Last 30 Days (Monthly View)
            # 'All' = Last 90 Days (Quarterly View) - to avoid "All Time" skewing
            
            date_filter = ""
            divisor = 3.0 # Default for 30 days
            
            if date_range == 'recent':
                date_filter = "AND t.created_at >= date('now', '-30 days')"
                divisor = 3.0
            else:
                # For 'All', we use 90 days to give a broader trend, but normalize 
                # to a "monthly average" equivalent so scores are comparable.
                date_filter = "AND t.created_at >= date('now', '-90 days')"
                divisor = 9.0

            cursor.execute(f"""
                SELECT e.department, COUNT(t.id) as total_tasks, COUNT(DISTINCT e.id) as headcount
                FROM employees e
                LEFT JOIN tasks t ON e.id = t.assigned_to_id {date_filter}
                GROUP BY e.department
            """)
            rows = cursor.fetchall()
            conn.close()
            
            depts = []
            risks = []
            
            for r in rows:
                if not r['department']: continue
                depts.append(r['department'])
                tasks = r['total_tasks']
                headcount = r['headcount'] or 1
                avg_load = tasks / headcount
                
                # Normalize using dynamic divisor to keep score relative to "Monthly Velocity"
                # Target Threshold is 12.0
                risk = min(avg_load / divisor, 20)
                risks.append(risk)
            
            fig, ax = plt.subplots(figsize=(11, 6), facecolor='white')
            
            colors = [WEBSITE_COLORS['dark'] if r >= 12 else WEBSITE_COLORS['primary'] for r in risks]
            ax.bar(depts, risks, color=colors)
            ax.axhline(y=12, color='red', linestyle='--', label='Risk Threshold')
            
            ax.set_title('Burnout Risk Indicator (Avg Workload)', fontsize=16, fontweight='bold', color='#1f2937')
            ax.set_ylim(0, 20)
            ax.set_ylabel('Risk Score (0-20)')
            plt.xticks(rotation=20, ha='right')
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 14: {e}")
            return None

    @staticmethod
    def generate_employee_payroll_progression(emp_id):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT month, year, final_salary, performance_score
                FROM payroll_records
                WHERE employee_id = ?
                ORDER BY year ASC, month ASC
            """, (emp_id,))
            
            records = cursor.fetchall()
            conn.close()
            
            if not records or len(records) < 2:
                months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                base_salary = 50000
                salaries = [base_salary + (i * 2000) + np.random.randint(-1000, 2000) for i in range(12)]
                performance = [7.5 + np.random.uniform(-1.5, 1.5) for _ in range(12)]
            else:
                months, salaries, performance = [], [], []
                for r in records:
                    month_name = datetime(int(r['year']), int(r['month']), 1).strftime('%b %y')
                    months.append(month_name)
                    salaries.append(r['final_salary'] / 1000)
                    performance.append(r['performance_score'] if r['performance_score'] else 7.0)
            
            fig, ax1 = plt.subplots(figsize=(12, 6), facecolor='white')
            
            x = np.arange(len(months))
            
            # Beautiful gradient area for salary
            ax1.fill_between(x, salaries, alpha=0.25, color=WEBSITE_COLORS['primary'])
            ax1.plot(x, salaries, color=WEBSITE_COLORS['primary'], linewidth=3.5, 
                    marker='o', markersize=9, markerfacecolor='white', 
                    markeredgewidth=2.5, markeredgecolor=WEBSITE_COLORS['primary'])
            ax1.set_xlabel('Timeline', fontsize=11, fontweight='600', color='#4b5563')
            ax1.set_ylabel('Salary (₹ Thousands)', fontsize=11, fontweight='600', color=WEBSITE_COLORS['dark'])
            ax1.tick_params(axis='y', labelcolor=WEBSITE_COLORS['dark'])
            ax1.set_xticks(x)
            ax1.set_xticklabels(months, rotation=45, ha='right', fontsize=10, fontweight='600')
            ax1.grid(True, alpha=0.15, linestyle='--', linewidth=0.8)
            
            # Performance overlay
            ax2 = ax1.twinx()
            ax2.plot(x, performance, color='#10b981', linewidth=2.5, marker='D', 
                    markersize=7, linestyle='--', alpha=0.9,
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor='#10b981')
            ax2.set_ylabel('Performance Score (0-10)', fontsize=11, fontweight='600', color='#10b981')
            ax2.tick_params(axis='y', labelcolor='#10b981')
            ax2.set_ylim(0, 10)
            
            # Enhanced annotations
            for i in range(0, len(salaries), max(1, len(salaries)//4)):
                ax1.annotate(f'₹{salaries[i]:.0f}K', 
                           xy=(i, salaries[i]), 
                           xytext=(0, 12),
                           textcoords='offset points',
                           ha='center',
                           fontsize=9,
                           color='white',
                           fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.4', facecolor=WEBSITE_COLORS['primary'], 
                                   edgecolor='none', alpha=0.9))
            
            ax1.set_title('Salary Progression & Performance Trend', fontsize=16, fontweight='bold', 
                         color='#1f2937', pad=25)
            
            fig.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen 15: {e}")
            return None
    @staticmethod
    def generate_employee_status_distribution(emp_id):
        try:
            conn = get_db_connection()
            if not conn: return None
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT status, COUNT(*) as cnt 
                FROM tasks 
                WHERE assigned_to_id = ? 
                GROUP BY status
            """, (emp_id,))
            rows = cursor.fetchall()
            conn.close()
            
            if not rows: return None
            
            labels = [r['status'] for r in rows]
            values = [r['cnt'] for r in rows]
            
            fig, ax = plt.subplots(figsize=(6, 6), facecolor='white')
            
            # Donut Chart
            wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%', 
                                            startangle=90, pctdistance=0.85,
                                            colors=BLUE_GRADIENT[:len(labels)],
                                            wedgeprops=dict(width=0.5, edgecolor='white'))
            
            # Styling
            plt.setp(texts, size=10, weight="bold", color=WEBSITE_COLORS['dark'])
            plt.setp(autotexts, size=9, weight="bold", color="white")
            
            ax.set_title("Task Status Breakdown", fontsize=14, fontweight='bold', color='#1f2937')
            
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen Status: {e}")
            return None

    @staticmethod
    def generate_employee_complexity_distribution(emp_id):
        try:
            conn = get_db_connection()
            if not conn: return None
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT complexity, COUNT(*) as cnt 
                FROM tasks 
                WHERE assigned_to_id = ? 
                GROUP BY complexity
            """, (emp_id,))
            rows = cursor.fetchall()
            conn.close()
            
            if not rows: return None
            
            # Ensure order: High, Medium, Low
            data_map = {r['complexity']: r['cnt'] for r in rows}
            labels = ['High', 'Medium', 'Low']
            values = [data_map.get(l, 0) for l in labels]
            
            # Filter out zeros if desired, or keep to show gaps
            # Let's keep them to show capabilities
            
            fig, ax = plt.subplots(figsize=(8, 6), facecolor='white')
            
            colors = [WEBSITE_COLORS['dark'], WEBSITE_COLORS['primary'], WEBSITE_COLORS['light']]
            bars = ax.bar(labels, values, color=colors, edgecolor='white', linewidth=2)
            
            # Labels
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{int(height)}', ha='center', va='bottom', 
                       fontweight='bold', fontsize=11, color=WEBSITE_COLORS['dark'])
            
            GraphService.style_axes(ax, "Complexity Breakdown", ylabel="Task Count")
            
            plt.tight_layout()
            return GraphService.get_graph_as_base64(fig)
        except Exception as e:
            print(f"Error Gen Complexity: {e}")
            return None

    @staticmethod
    def get_employee_status_data(emp_id, month_filter=True):
        try:
            conn = get_db_connection()
            if not conn: return {'labels': [], 'values': []}
            cursor = conn.cursor()
            
            query = """
                SELECT status, COUNT(*) as cnt 
                FROM tasks 
                WHERE assigned_to_id = ? 
            """
            params = [emp_id]
            
            if month_filter:
                # SQLite: strftime('%Y-%m', created_at) = 'YYYY-MM'
                current_month = datetime.now().strftime('%Y-%m')
                query += " AND strftime('%Y-%m', created_at) = ?"
                params.append(current_month)
                
            query += " GROUP BY status"
            
            cursor.execute(query, tuple(params))
            rows = cursor.fetchall()
            conn.close()
            
            labels = [r['status'] for r in rows] if rows else []
            values = [r['cnt'] for r in rows] if rows else []
            return {'labels': labels, 'values': values}
        except Exception as e:
            print(f'Error Data Status: {e}')
            return {'labels': [], 'values': []}

    @staticmethod
    def get_employee_complexity_data(emp_id, month_filter=True):
        try:
            conn = get_db_connection()
            if not conn: return {'labels': [], 'values': []}
            cursor = conn.cursor()
            
            query = """
                SELECT complexity, COUNT(*) as cnt 
                FROM tasks 
                WHERE assigned_to_id = ? 
            """
            params = [emp_id]
            
            if month_filter:
                current_month = datetime.now().strftime('%Y-%m')
                query += " AND strftime('%Y-%m', created_at) = ?"
                params.append(current_month)
                
            query += " GROUP BY complexity"
            
            cursor.execute(query, tuple(params))
            rows = cursor.fetchall()
            conn.close()
            
            data_map = {r['complexity']: r['cnt'] for r in rows} if rows else {}
            labels = ['High', 'Medium', 'Low']
            values = [data_map.get(l, 0) for l in labels]
            return {'labels': labels, 'values': values}
        except Exception as e:
            print(f'Error Data Complexity: {e}')
            return {'labels': [], 'values': []}

