import streamlit as st
import requests
import os
import time
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="PDF to Excel Converter",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Inject custom CSS
def inject_css():
    with open('style.css') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

inject_css()

# API configuration
API_BASE_URL = "http://localhost:5000/api"  # Change in production

class PDFConverterApp:
    def __init__(self):
        self.session_state = st.session_state
        if 'converted_files' not in self.session_state:
            self.session_state.converted_files = []
    
    def render_header(self):
        st.markdown("""
            <div class="header">
                <h1>📊 PDF to Excel Converter</h1>
                <p>Convert your PDF tables to Excel spreadsheets instantly</p>
            </div>
        """, unsafe_allow_html=True)
    
    def render_upload_section(self):
        st.markdown("""
            <div class="section">
                <h2>📁 Upload PDF File</h2>
                <p>Select your PDF file to convert it to Excel format</p>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                "Choose PDF file", 
                type="pdf",
                label_visibility="collapsed"
            )
            
            if uploaded_file is not None:
                st.markdown(f"""
                    <div class="file-info">
                        <div class="file-details">
                            <strong>Selected File:</strong> {uploaded_file.name}<br>
                            <strong>Size:</strong> {self.format_file_size(uploaded_file.size)}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                if st.button("🚀 Convert to Excel", use_container_width=True, type="primary"):
                    self.process_file(uploaded_file)
        
        with col2:
            st.markdown("""
                <div class="features">
                    <h3>✨ Features</h3>
                    <div class="feature-item">⚡ Fast Processing</div>
                    <div class="feature-item">🔒 Secure & Private</div>
                    <div class="feature-item">🎯 High Accuracy</div>
                    <div class="feature-item">📱 Easy to Use</div>
                </div>
            """, unsafe_allow_html=True)
    
    def render_progress_section(self, progress, status):
        st.markdown("""
            <div class="progress-section">
                <h3>🔄 Processing Your File</h3>
            </div>
        """, unsafe_allow_html=True)
        
        progress_bar = st.progress(progress)
        st.write(f"**Status:** {status}")
        
        if progress == 100:
            time.sleep(1)  # Show completion briefly
            st.success("✅ Conversion completed successfully!")
            return True
        return False
    
    def render_result_section(self, result):
        st.markdown("""
            <div class="result-section">
                <h3>✅ Conversion Successful!</h3>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
                <div class="result-details">
                    <h4>Conversion Details</h4>
            """, unsafe_allow_html=True)
            
            st.write(f"**Original File:** {result.get('original_name', 'N/A')}")
            st.write(f"**Excel File Size:** {self.format_file_size(result['file_size'])}")
            st.write(f"**Pages Processed:** {result['pages_processed']}")
            st.write(f"**Processing Time:** {result.get('processing_time', 'Few seconds')}")
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            download_url = f"{API_BASE_URL}/download/{result['filename']}"
            st.markdown(f"""
                <div class="download-section">
                    <h4>Download Your File</h4>
                    <p>Your Excel file is ready for download</p>
                    <a href="{download_url}" target="_blank">
                        <button class="download-btn">📥 Download Excel File</button>
                    </a>
                </div>
            """, unsafe_allow_html=True)
            
            if st.button("🔄 Convert Another File", use_container_width=True):
                st.rerun()
    
    def render_history_section(self):
        if self.session_state.converted_files:
            st.markdown("""
                <div class="history-section">
                    <h3>📚 Conversion History</h3>
                </div>
            """, unsafe_allow_html=True)
            
            for file in self.session_state.converted_files[-5:]:  # Show last 5 files
                with st.expander(f"{file['original_name']} - {file['timestamp']}"):
                    st.write(f"**Size:** {self.format_file_size(file['file_size'])}")
                    st.write(f"**Pages:** {file['pages_processed']}")
                    
                    download_url = f"{API_BASE_URL}/download/{file['filename']}"
                    st.markdown(f'<a href="{download_url}" target="_blank"><button>Download Again</button></a>', 
                               unsafe_allow_html=True)
    
    def process_file(self, uploaded_file):
        try:
            # Show progress
            progress_placeholder = st.empty()
            status_placeholder = st.empty()
            
            # Upload progress
            progress_placeholder.progress(30)
            status_placeholder.write("**Status:** Uploading file to server...")
            
            # Prepare file for upload
            files = {'file': (uploaded_file.name, uploaded_file.getvalue(), 'application/pdf')}
            
            # Processing progress
            progress_placeholder.progress(60)
            status_placeholder.write("**Status:** Converting PDF to Excel...")
            
            # Send to API
            response = requests.post(f"{API_BASE_URL}/convert", files=files)
            
            if response.status_code == 200:
                result = response.json()
                
                if result['success']:
                    progress_placeholder.progress(100)
                    status_placeholder.write("**Status:** Conversion completed!")
                    
                    # Add to history
                    self.session_state.converted_files.append({
                        'original_name': uploaded_file.name,
                        'filename': result['filename'],
                        'file_size': result['file_size'],
                        'pages_processed': result['pages_processed'],
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
                    
                    # Show result
                    time.sleep(1)
                    progress_placeholder.empty()
                    status_placeholder.empty()
                    
                    result['original_name'] = uploaded_file.name
                    result['processing_time'] = "Few seconds"
                    self.render_result_section(result)
                    
                else:
                    st.error(f"Conversion failed: {result['error']}")
            else:
                st.error(f"API Error: {response.json().get('error', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            st.error("🚫 Cannot connect to the API server. Please make sure the backend is running on port 5000.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
    
    def format_file_size(self, size_bytes):
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0 Bytes"
        size_names = ["Bytes", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        return f"{size_bytes:.2f} {size_names[i]}"
    
    def run(self):
        self.render_header()
        self.render_upload_section()
        
        # Show history if available
        if self.session_state.converted_files:
            self.render_history_section()

# Run the app
if __name__ == "__main__":
    app = PDFConverterApp()
    app.run()