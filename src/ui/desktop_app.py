import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QTextEdit, QLineEdit, QPushButton,
                               QLabel, QFrame, QListWidget, QStackedWidget)
from PySide6.QtCore import Qt, QThread, Signal

# Instantiate your backend agent
from .app import MockPipelineRouterAgent  # Importing mock engine used above
# --- Worker Thread to prevent UI Freezing during API Calls ---
class AgentWorker(QThread):
    finished = Signal(dict)

    def __init__(self, query, agent):
        super().__init__()
        self.query = query
        self.agent = agent

    def run(self):
        # Call the backend processing logic asynchronously
        result = self.agent.process_query(self.query)
        self.finished.emit(result)


# --- Desktop Main Window ---
class PipelineAssistantWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pipeline Documentation Assistant")
        self.resize(700, 600)


        self.agent = MockPipelineRouterAgent()

        self.init_ui()

    def init_ui(self):
        # Main Layout container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Header
        self.header = QLabel("Production Pipeline Assistant")
        self.header.setStyleSheet("font-size: 16px; font-weight: bold;")
        main_layout.addWidget(self.header)

        # Output Area (Scrollable text)
        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)
        self.output_area.setPlaceholderText("Answers, scripts, and logs will be shown here...")
        main_layout.addWidget(self.output_area)

        # Dynamic Extra Panel (For showing citations or logs)
        self.citation_label = QLabel("Source Citations / Logs:")
        self.citation_label.setStyleSheet("font-weight: bold;")
        main_layout.addWidget(self.citation_label)

        self.extra_list = QListWidget()
        self.extra_list.setMaximumHeight(120)
        main_layout.addWidget(self.extra_list)

        # Input Section (Bottom)
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask a pipeline question (e.g., How do I setup my Unreal Workspace?)...")
        self.input_field.returnPressed.connect(self.start_query_processing)

        self.submit_btn = QPushButton("Submit")
        self.submit_btn.clicked.connect(self.start_query_processing)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.submit_btn)
        main_layout.addLayout(input_layout)

    def start_query_processing(self):
        query = self.input_field.text().strip()
        if not query:
            return

        self.submit_btn.setEnabled(False)
        self.input_field.setEnabled(False)
        self.output_area.setText("Processing query, routing to optimal backend agent...")
        self.extra_list.clear()

        # Hand off task to worker thread so UI doesn't crash/freeze
        self.worker = AgentWorker(query, self.agent)
        self.worker.finished.connect(self.handle_response)
        self.worker.start()

    def handle_response(self, response: dict):
        self.submit_btn.setEnabled(True)
        self.input_field.setEnabled(True)
        self.input_field.clear()

        resolved_by = response.get("resolved_by", "Unknown")
        answer = response.get("answer", "")

        # Populate text output area
        formatted_text = f"<b>Engine:</b> {resolved_by}<br><br>{answer}"
        self.output_area.setHtml(formatted_text)

        # Populate bottom dynamic frame based on resolving engine
        if resolved_by == "LlamaIndex" and "citations" in response:
            self.citation_label.setText("📄 Documentation Citations:")
            for cite in response["citations"]:
                self.extra_list.addItem(f"Source: {cite['source_file']} (Lines: {cite['line_range']})")

        elif resolved_by == "LangChain/LangGraph" and "execution_steps" in response:
            self.citation_label.setText("⚙️ Automation Setup Steps Run:")
            for step in response["execution_steps"]:
                self.extra_list.addItem(step)

        else:
            self.citation_label.setText("📊 Structured PDF Tables Extracted:")
            self.extra_list.addItem(str(response.get("extracted_data", "")))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PipelineAssistantWindow()
    window.show()
    sys.exit(app.exec())