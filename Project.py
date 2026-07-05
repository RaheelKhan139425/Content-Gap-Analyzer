import sys
import re
from collections import Counter, defaultdict
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

# ============================================================
# CONTENT GAP ANALYZER ENGINE
# ============================================================

class ContentAnalyzer:
    """Core analysis engine for content gap detection"""
    
    def __init__(self):
        self.topics = []
        self.categories = {}
        self.gaps = []
        
    def extract_topics_from_text(self, text):
        """Extract topics from text using pattern matching"""
        # Common AI/ML topic patterns
        topic_patterns = [
            r'Python\s+Foundations', r'Variables', r'Data\s+Types', 
            r'Strings?', r'Lists?', r'Tuples?', r'Dictionaries?',
            r'Functions?', r'Loops?', r'If-Else', r'Nested\s+If',
            r'BFS', r'DFS', r'DLS', r'IDS', r'UCS', r'A\*',
            r'Greedy\s+Search', r'Heuristic', r'Graph', r'Queue',
            r'Stack', r'Priority\s+Queue', r'Recursion', r'Lambda',
            r'GUI', r'PyQt5', r'Break', r'Continue', r'Pass',
            r'User\s+Input', r'Type\s+Conversion', r'Literals',
            r'Operators', r'Identifiers', r'Keywords', r'Indentation',
            r'Built-in\s+Functions', r'Sets?', r'Recursion'
        ]
        
        extracted = []
        for pattern in topic_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            extracted.extend(matches)
        
        # Also extract module titles from lab manual
        module_matches = re.findall(r'Module\s+\d+.*?(?=\n)', text, re.IGNORECASE)
        for match in module_matches:
            topic = re.sub(r'Module\s+\d+:\s*', '', match).strip()
            if topic and len(topic) < 50:
                extracted.append(topic)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_topics = []
        for topic in extracted:
            topic_lower = topic.lower()
            if topic_lower not in seen:
                seen.add(topic_lower)
                unique_topics.append(topic)
        
        self.topics = unique_topics
        return self.topics
    
    def categorize_topics(self):
        """Categorize topics into logical groups"""
        categories = {
            'Python Fundamentals': ['python foundations', 'variables', 'data types', 
                                    'keywords', 'identifiers', 'literals', 'operators',
                                    'indentation', 'built-in functions', 'type conversion',
                                    'user input'],
            
            'Control Flow': ['if-else', 'nested if', 'loops', 'break', 'continue', 
                            'pass', 'nested loops', 'guessing game'],
            
            'Data Structures': ['strings', 'lists', 'tuples', 'sets', 'dictionaries',
                               'accessing substring', 'editing strings', 'deleting strings'],
            
            'Functions & Advanced': ['functions', 'lambda', 'recursion', 'python deep dive'],
            
            'Search Algorithms': ['bfs', 'dfs', 'dls', 'ids', 'ucs', 'a*', 'greedy search',
                                 'graph', 'queue', 'stack', 'priority queue', 'heuristic'],
            
            'GUI Development': ['gui', 'pyqt5']
        }
        
        categorized = defaultdict(list)
        uncategorized = []
        
        for topic in self.topics:
            topic_lower = topic.lower()
            found = False
            for category, keywords in categories.items():
                for keyword in keywords:
                    if keyword in topic_lower:
                        categorized[category].append(topic)
                        found = True
                        break
                if found:
                    break
            if not found:
                uncategorized.append(topic)
        
        if uncategorized:
            categorized['Other Topics'] = uncategorized
        
        self.categories = dict(categorized)
        return self.categories
    
    def find_gaps(self):
        """Identify gaps in the content coverage"""
        ideal_topics = {
            'Python Fundamentals': ['Variables', 'Data Types', 'Keywords', 'Identifiers',
                                   'Literals', 'Operators', 'Type Conversion', 'User Input',
                                   'Indentation', 'Built-in Functions'],
            'Control Flow': ['If-Else', 'Nested If', 'Loops', 'Break', 'Continue',
                            'Pass', 'Nested Loops'],
            'Data Structures': ['Lists', 'Tuples', 'Dictionaries', 'Sets', 'Strings',
                               'String Manipulation'],
            'Functions': ['Function Definition', 'Parameters', 'Return Values',
                         'Lambda Functions', 'Recursion', 'Scope'],
            'Search Algorithms': ['BFS', 'DFS', 'DLS', 'IDS', 'UCS', 'A*', 'GBFS',
                                 'Graph Representation', 'Heuristics'],
            'Advanced': ['GUI Development', 'PyQt5', 'Event Handling', 'Widgets']
        }
        
        gaps = []
        covered = set(t.lower() for t in self.topics)
        
        for category, topics in ideal_topics.items():
            for topic in topics:
                topic_lower = topic.lower()
                # Check if topic or its variations are covered
                is_covered = any(
                    topic_lower in covered_topic or 
                    covered_topic in topic_lower
                    for covered_topic in covered
                )
                if not is_covered:
                    gaps.append({
                        'category': category,
                        'topic': topic,
                        'severity': 'High' if topic in ['A*', 'UCS', 'PyQt5'] else 'Medium'
                    })
        
        self.gaps = gaps
        return gaps
    
    def generate_report(self):
        """Generate a comprehensive gap analysis report"""
        report = {
            'total_topics': len(self.topics),
            'categories': self.categories,
            'gaps': self.gaps,
            'coverage_percentage': self.calculate_coverage()
        }
        return report
    
    def calculate_coverage(self):
        """Calculate coverage percentage"""
        # These are the total number of topics in each category
        ideal_topic_counts = {
            'Python Fundamentals': 10,
            'Control Flow': 7,
            'Data Structures': 6,
            'Functions': 6,
            'Search Algorithms': 7,
            'Advanced': 4
        }
        
        total_ideal = sum(ideal_topic_counts.values())
        covered = len(self.topics)
        
        # Calculate percentage, cap at 100%
        if total_ideal > 0:
            percentage = min(100, int((covered / total_ideal) * 100))
        else:
            percentage = 0
        
        return percentage


# ============================================================
# PYQT5 GUI
# ============================================================

class ContentGapAnalyzerGUI(QMainWindow):
    """Main GUI window for Content Gap Analyzer"""
    
    def __init__(self):
        super().__init__()
        self.analyzer = ContentAnalyzer()
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        # Main window settings
        self.setWindowTitle("Content Gap Analyzer - AI/ML Curriculum")
        self.setGeometry(100, 100, 1200, 750)
        
        # Set application style
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
            QLabel {
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton {
                background-color: #4a6fa5;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #3a5a8a;
            }
            QPushButton:pressed {
                background-color: #2a4a7a;
            }
            QPushButton#analyzeBtn {
                background-color: #28a745;
                font-size: 16px;
                padding: 12px 30px;
            }
            QPushButton#analyzeBtn:hover {
                background-color: #218838;
            }
            QPushButton#resetBtn {
                background-color: #dc3545;
            }
            QPushButton#resetBtn:hover {
                background-color: #c82333;
            }
            QTextEdit {
                border: 2px solid #ced4da;
                border-radius: 8px;
                padding: 10px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
                background-color: white;
            }
            QTextEdit:focus {
                border-color: #4a6fa5;
            }
            QListWidget {
                border: 2px solid #ced4da;
                border-radius: 8px;
                padding: 5px;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
                background-color: white;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background-color: #4a6fa5;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #e9ecef;
            }
            QTabWidget::pane {
                border: 2px solid #ced4da;
                border-radius: 8px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #e9ecef;
                padding: 8px 20px;
                margin-right: 4px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #4a6fa5;
                color: white;
            }
            QTabBar::tab:hover:!selected {
                background-color: #dee2e6;
            }
            QGroupBox {
                font-weight: bold;
                font-family: 'Segoe UI', Arial, sans-serif;
                border: 2px solid #ced4da;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 10px;
                background-color: rgba(255,255,255,0.5);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px;
                background-color: white;
                border-radius: 4px;
                color: #4a6fa5;
            }
            QProgressBar {
                border: 2px solid #ced4da;
                border-radius: 8px;
                text-align: center;
                height: 25px;
                background-color: white;
            }
            QProgressBar::chunk {
                background-color: #28a745;
                border-radius: 6px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #28a745, stop:1 #20c997);
            }
            QScrollBar:vertical {
                background-color: #f8f9fa;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #4a6fa5;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # ===== HEADER =====
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        
        title_label = QLabel("Content Gap Analyzer")
        title_label.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #2c3e50;
            font-family: 'Segoe UI', Arial, sans-serif;
        """)
        
        subtitle_label = QLabel("AI/ML Curriculum Analysis - Lab Manual 2026")
        subtitle_label.setStyleSheet("""
            font-size: 14px;
            color: #6c757d;
            font-family: 'Segoe UI', Arial, sans-serif;
        """)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(subtitle_label)
        
        main_layout.addWidget(header_widget)
        
        # ===== MAIN CONTENT AREA =====
        content_layout = QHBoxLayout()
        
        # ---- LEFT PANEL ----
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(10)
        
        # Input section
        input_group = QGroupBox("Input Topics")
        input_layout = QVBoxLayout(input_group)
        
        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("Paste your topics here or click 'Load from Lab Manual'...")
        self.input_text.setMinimumHeight(200)
        input_layout.addWidget(self.input_text)
        
        # Button row
        btn_layout = QHBoxLayout()
        self.load_btn = QPushButton("Load from Lab Manual")
        self.load_btn.clicked.connect(self.load_lab_manual)
        self.load_btn.setStyleSheet("background-color: #17a2b8;")
        
        self.analyze_btn = QPushButton("Analyze Content")
        self.analyze_btn.setObjectName("analyzeBtn")
        self.analyze_btn.clicked.connect(self.analyze_content)
        
        self.reset_btn = QPushButton("Reset")
        self.reset_btn.setObjectName("resetBtn")
        self.reset_btn.clicked.connect(self.reset_all)
        
        btn_layout.addWidget(self.load_btn)
        btn_layout.addWidget(self.analyze_btn)
        btn_layout.addWidget(self.reset_btn)
        input_layout.addLayout(btn_layout)
        
        left_layout.addWidget(input_group)
        
        # Topics display
        topics_group = QGroupBox("Extracted Topics")
        topics_layout = QVBoxLayout(topics_group)
        
        self.topics_list = QListWidget()
        self.topics_list.setSelectionMode(QListWidget.MultiSelection)
        topics_layout.addWidget(self.topics_list)
        
        # Topic count label
        self.topic_count_label = QLabel("Topics Found: 0")
        self.topic_count_label.setStyleSheet("color: #6c757d; font-weight: bold;")
        topics_layout.addWidget(self.topic_count_label)
        
        left_layout.addWidget(topics_group)
        
        # ---- RIGHT PANEL ----
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(10)
        
        # Tab widget for results
        self.tab_widget = QTabWidget()
        
        # Tab 1: Gap Analysis
        gap_tab = QWidget()
        gap_layout = QVBoxLayout(gap_tab)
        
        # Coverage progress
        coverage_layout = QHBoxLayout()
        coverage_label = QLabel("Coverage:")
        coverage_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.coverage_bar = QProgressBar()
        self.coverage_bar.setRange(0, 100)
        self.coverage_bar.setValue(0)
        self.coverage_bar.setFormat(" %p% ")
        coverage_layout.addWidget(coverage_label)
        coverage_layout.addWidget(self.coverage_bar)
        gap_layout.addLayout(coverage_layout)
        
        # Gap list
        gap_label = QLabel("Identified Gaps:")
        gap_label.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 10px;")
        gap_layout.addWidget(gap_label)
        
        self.gap_list = QListWidget()
        gap_layout.addWidget(self.gap_list)
        
        self.tab_widget.addTab(gap_tab, "Gap Analysis")
        
        # Tab 2: Category Breakdown
        category_tab = QWidget()
        category_layout = QVBoxLayout(category_tab)
        
        self.category_list = QListWidget()
        self.category_list.setWordWrap(True)
        category_layout.addWidget(self.category_list)
        
        self.tab_widget.addTab(category_tab, "Categories")
        
        # Tab 3: Full Report
        report_tab = QWidget()
        report_layout = QVBoxLayout(report_tab)
        
        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        report_layout.addWidget(self.report_text)
        
        self.tab_widget.addTab(report_tab, "Full Report")
        
        right_layout.addWidget(self.tab_widget)
        
        # ---- ASSEMBLE PANELS ----
        content_layout.addWidget(left_panel, stretch=1)
        content_layout.addWidget(right_panel, stretch=1)
        main_layout.addLayout(content_layout)
        
        # ===== STATUS BAR =====
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready. Load a dataset or paste topics to begin.")
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #f8f9fa;
                color: #212529;
                padding: 5px 10px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        
    def load_lab_manual(self):
        """Load the lab manual content"""
        # This is the content from your lab manual
        lab_content = """
        AI / ML INTERNSHIP 2026
        Comprehensive AI Lab Manual
        
        Python Foundations | Data Structures | Graph Search Algorithms
        
        Module 1: Python Foundations - Variables, I/O, Strings
        Module 2: Control Flow - If-Else, Loops, Break/Continue
        Module 3: Data Structures - Lists, Tuples, Dictionaries
        Module 4: Functions - User-Defined, Default Params, Return
        Module 5: BFS - Breadth-First Search
        Module 6: DFS & DLS - Depth-First & Depth-Limited Search
        Module 7: IDS & GBFS - Iterative Deepening & Greedy Search
        Module 8: UCS - Uniform Cost Search
        Module 9: A* Search Algorithm
        
        Topics: data type, variables, keyword, identifier, user input, 
        type conversion, literal, operator, if else, nested if else, 
        indentation, loops, break, continue, pass, nested loops, 
        guessing game, built-in functions, strings, accessing substring, 
        editing, deleting string, list, tuple, set, dictionary, lambda, 
        recursion, python deep dive, functions, GUI
        """
        self.input_text.setText(lab_content)
        self.status_bar.showMessage("Lab manual loaded successfully!")
        
    def analyze_content(self):
        """Run the content analysis"""
        text = self.input_text.toPlainText()
        
        if not text.strip():
            QMessageBox.warning(self, "Warning", "Please enter some topics or load the lab manual first!")
            return
        
        self.status_bar.showMessage("Analyzing content...")
        
        # Run analysis
        topics = self.analyzer.extract_topics_from_text(text)
        categories = self.analyzer.categorize_topics()
        gaps = self.analyzer.find_gaps()
        report = self.analyzer.generate_report()
        
        # Update topics list
        self.topics_list.clear()
        for topic in sorted(topics):
            self.topics_list.addItem(topic)
        self.topic_count_label.setText(f"Topics Found: {len(topics)}")
        
        # Update coverage
        coverage = report['coverage_percentage']
        self.coverage_bar.setValue(coverage)
        
        # Update gaps
        self.gap_list.clear()
        if gaps:
            for gap in gaps:
                if gap['severity'] == 'High':
                    item_text = f"[HIGH] {gap['category']}: {gap['topic']}"
                else:
                    item_text = f"[MEDIUM] {gap['category']}: {gap['topic']}"
                self.gap_list.addItem(item_text)
                
                # Color code severity
                item = self.gap_list.item(self.gap_list.count() - 1)
                if gap['severity'] == 'High':
                    item.setForeground(QColor(220, 53, 69))  # Red
                else:
                    item.setForeground(QColor(255, 193, 7))  # Yellow
        else:
            self.gap_list.addItem("No gaps detected! Great coverage!")
        
        # Update categories
        self.category_list.clear()
        for category, topic_list in categories.items():
            item_text = f"{category} ({len(topic_list)} topics)"
            self.category_list.addItem(item_text)
            # Add subtopics as children
            for topic in topic_list[:5]:  # Show first 5
                sub_item = f"   - {topic}"
                self.category_list.addItem(sub_item)
            if len(topic_list) > 5:
                self.category_list.addItem(f"   - ... and {len(topic_list)-5} more")
        
        # Update report
        report_text = self.generate_report_text(report, topics)
        self.report_text.setText(report_text)
        
        self.status_bar.showMessage(f"Analysis complete! Found {len(topics)} topics, {len(gaps)} gaps identified.")
        
    def generate_report_text(self, report, topics):
        """Generate formatted report text"""
        text = "=" * 60 + "\n"
        text += "CONTENT GAP ANALYSIS REPORT\n"
        text += "=" * 60 + "\n\n"
        
        text += f"Total Topics Analyzed: {report['total_topics']}\n"
        text += f"Coverage: {report['coverage_percentage']}%\n"
        text += f"Gaps Identified: {len(report['gaps'])}\n\n"
        
        text += "-" * 60 + "\n"
        text += "CATEGORY BREAKDOWN\n"
        text += "-" * 60 + "\n"
        
        for category, topic_list in report['categories'].items():
            text += f"\n{category} ({len(topic_list)} topics):\n"
            for topic in topic_list:
                text += f"  * {topic}\n"
        
        text += "\n" + "-" * 60 + "\n"
        text += "GAP ANALYSIS\n"
        text += "-" * 60 + "\n"
        
        if report['gaps']:
            for gap in report['gaps']:
                text += f"\n[{gap['severity']}] {gap['category']}: {gap['topic']}\n"
        else:
            text += "\nNo gaps detected! Excellent coverage!\n"
        
        text += "\n" + "=" * 60 + "\n"
        text += "RECOMMENDATIONS\n"
        text += "=" * 60 + "\n"
        
        if report['gaps']:
            text += "\nPriority topics to add:\n"
            high_priority = [g for g in report['gaps'] if g['severity'] == 'High']
            for gap in high_priority[:3]:
                text += f"  * {gap['topic']} (from {gap['category']})\n"
        else:
            text += "\nYour curriculum is well-balanced!\n"
        
        return text
    
    def reset_all(self):
        """Reset all fields"""
        self.input_text.clear()
        self.topics_list.clear()
        self.gap_list.clear()
        self.category_list.clear()
        self.report_text.clear()
        self.coverage_bar.setValue(0)
        self.topic_count_label.setText("Topics Found: 0")
        self.status_bar.showMessage("Reset complete. Ready for new input.")


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Content Gap Analyzer")
    app.setApplicationDisplayName("Content Gap Analyzer - AI/ML")
    app.setOrganizationName("AI Internship 2026")
    
    # Create and show the main window
    window = ContentGapAnalyzerGUI()
    window.show()
    
    # Execute the application
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()