import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Task Management",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme and styling
st.markdown("""
    <style>
    /* Sidebar styling - adapts to theme */
    [data-testid="stSidebar"] {
        background-color: var(--sidebar-background-color);
    }
    
    /* Force sidebar colors based on theme */
    [data-testid="stSidebar"][data-baseweb="base-provider"] {
        background-color: #2b2d31;
    }
    
    @media (prefers-color-scheme: light) {
        [data-testid="stSidebar"] {
            background-color: #f0f2f6 !important;
        }
    }
    
    /* Navigation header */
    .nav-header {
        color: var(--text-color);
        font-size: 20px;
        font-weight: bold;
        padding: 20px 0 10px 0;
        letter-spacing: 1px;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border: 1px solid var(--secondary-background-color);
        border-radius: 8px;
        padding: 12px;
        font-size: 14px;
        font-weight: 500;
        margin-bottom: 10px;
    }
    
    .stButton > button:hover {
        background-color: var(--secondary-background-color);
        opacity: 0.8;
    }
    
    /* Radio button styling */
    .stRadio > label {
        color: var(--text-color);
        font-weight: 600;
        font-size: 14px;
    }
    
    .stRadio > div {
        background-color: transparent;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border-radius: 8px;
        font-weight: 600;
    }
    
    /* Main content area - remove all padding */
    .main-content {
        padding: 0px 20px !important;
    }
    
    /* Remove all top padding and margins from the container */
    .main .block-container {
        padding-top: 0rem !important;
        margin-top: 0rem !important;
        padding-bottom: 1rem;
    }
    
    /* Title styling - absolutely minimal spacing */
    h1 {
        margin-top: 0rem !important;
        padding-top: 0rem !important;
        margin-bottom: 0.2rem !important;
        line-height: 1.2 !important;
        color: var(--text-color) !important;
    }
    
    /* Remove spacing after horizontal rule */
    hr {
        margin-top: 0.2rem !important;
        margin-bottom: 0.3rem !important;
    }
    
    /* Reduce spacing in forms and inputs */
    .stTextInput, .stMultiSelect, .stNumberInput {
        margin-bottom: 0rem !important;
        margin-top: 0rem !important;
    }
    
    /* Remove extra spacing above dataframes */
    [data-testid="stDataFrame"] {
        margin-top: 0.3rem !important;
    }
    
    /* Reduce spacing between elements */
    .element-container {
        margin-bottom: 0.3rem !important;
    }
    
    /* Make the task count text smaller and closer */
    .stMarkdown p {
        margin-bottom: 0.2rem !important;
        color: var(--text-color) !important;
    }
    
    /* Section headers */
    .section-header {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-color);
        margin-top: 20px;
        margin-bottom: 10px;
    }
    
    /* Force text color for better visibility */
    body, p, span, div {
        color: var(--text-color) !important;
    }
    </style>
""", unsafe_allow_html=True)

# Configuration file path
CONFIG_FILE = "navigation_config.json"
TASKS_FILE = "tasks_database.csv"
SETTINGS_FILE = "app_settings.json"

# Default configuration (Categories and Sub-Categories) - EMPTY by default
DEFAULT_CONFIG = {}

# Default app settings
DEFAULT_SETTINGS = {
    "theme": "dark",
    "date_format": "YYYY-MM-DD",
    "compact_view": False
}

# Load app settings
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except:
            return DEFAULT_SETTINGS.copy()
    return DEFAULT_SETTINGS.copy()

# Save app settings and update theme config
def save_settings(settings):
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=4)
    
    # Update Streamlit theme config
    update_theme_config(settings.get("theme", "dark"))

# Update theme configuration file
def update_theme_config(theme):
    config_dir = ".streamlit"
    config_file = os.path.join(config_dir, "config.toml")
    
    # Create .streamlit directory if it doesn't exist
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    # Theme configurations
    if theme == "dark":
        theme_config = """[theme]
base="dark"
primaryColor="#4CAF50"
backgroundColor="#0e1117"
secondaryBackgroundColor="#262730"
textColor="#fafafa"
font="sans serif"

[server]
headless = true
"""
    else:  # light
        theme_config = """[theme]
base="light"
primaryColor="#1976D2"
backgroundColor="#ffffff"
secondaryBackgroundColor="#f0f2f6"
textColor="#000000"
font="sans serif"

[server]
headless = true
"""
    
    # Write theme config
    with open(config_file, 'w') as f:
        f.write(theme_config)

# Load configuration from file
def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()

# Save configuration to file
def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

# Save tasks to CSV
def save_tasks(df):
    try:
        df.to_csv(TASKS_FILE, index=False, encoding='utf-8')
        return True
    except Exception as e:
        st.error(f"Error saving tasks: {e}")
        return False

# Get next Task ID
def get_next_task_id(df):
    if df.empty:
        return 1
    return int(df['Task ID'].max()) + 1

# Load tasks from CSV
def load_tasks():
    if os.path.exists(TASKS_FILE):
        try:
            # Try UTF-8 first
            df = pd.read_csv(TASKS_FILE, encoding='utf-8')
            
            # Check if file is empty or has no data
            if df.empty or len(df) == 0:
                return create_empty_dataframe()
            
            # Add Reminder Date column if it doesn't exist
            if 'Reminder Date' not in df.columns:
                df['Reminder Date'] = ""
            
            return df
        except UnicodeDecodeError:
            try:
                # Try with latin-1 encoding (common for Excel)
                df = pd.read_csv(TASKS_FILE, encoding='latin-1')
                if df.empty or len(df) == 0:
                    return create_empty_dataframe()
                if 'Reminder Date' not in df.columns:
                    df['Reminder Date'] = ""
                return df
            except Exception as e:
                try:
                    # Try with Windows encoding
                    df = pd.read_csv(TASKS_FILE, encoding='cp1252')
                    if df.empty or len(df) == 0:
                        return create_empty_dataframe()
                    if 'Reminder Date' not in df.columns:
                        df['Reminder Date'] = ""
                    return df
                except Exception as e:
                    return create_empty_dataframe()
        except Exception as e:
            return create_empty_dataframe()
    else:
        return create_empty_dataframe()

# Create empty dataframe with proper structure
def create_empty_dataframe():
    return pd.DataFrame(columns=[
        'Task ID', 'Task Name', 'Description', 'Status', 'Priority', 
        'Assigned To', 'Due Date', 'Created Date', 'Category', 
        'Sub-Category', 'Task-Project', 'Comments', 'File', 'URL', 'Reminder Date'
    ])

# Check for reminder notifications
def check_reminders(df):
    if df.empty or 'Reminder Date' not in df.columns:
        return []
    
    today = pd.Timestamp.now().date()
    reminders = []
    
    for idx, row in df.iterrows():
        if pd.notna(row['Reminder Date']) and row['Reminder Date'] != "":
            try:
                reminder_date = pd.to_datetime(row['Reminder Date']).date()
                if reminder_date <= today:
                    reminders.append({
                        'id': row['Task ID'],
                        'name': row['Task Name'],
                        'reminder_date': reminder_date,
                        'overdue': reminder_date < today
                    })
            except:
                pass
    
    return reminders

# Column order for display
COLUMN_ORDER = [
    'Task ID', 'Task Name', 'Description', 'Status', 'Task-Project', 
    'Comments', 'URL', 'File', 'Due Date', 'Created Date', 
    'Priority', 'Assigned To', 'Category', 'Sub-Category', 'Reminder Date'
]

# Column configuration
COLUMN_CONFIG = {
    "Task ID": st.column_config.NumberColumn("Task ID", width="small"),
    "Task Name": st.column_config.TextColumn("Task Name", width="medium"),
    "Description": st.column_config.TextColumn("Description", width="medium"),
    "Status": st.column_config.TextColumn("Status", width="small"),
    "Task-Project": st.column_config.TextColumn("Task-Project", width="small"),
    "Comments": st.column_config.TextColumn("Comments", width="medium"),
    "URL": st.column_config.LinkColumn("URL", width="small"),
    "File": st.column_config.LinkColumn("File", width="small"),
    "Due Date": st.column_config.DateColumn("Due Date", width="small"),
    "Created Date": st.column_config.DateColumn("Created Date", width="small"),
    "Priority": st.column_config.TextColumn("Priority", width="small"),
    "Assigned To": st.column_config.TextColumn("Assigned To", width="small"),
    "Category": st.column_config.TextColumn("Category", width="small"),
    "Sub-Category": st.column_config.TextColumn("Sub-Category", width="small"),
    "Reminder Date": st.column_config.DateColumn("🔔 Reminder", width="small"),
}

# Initialize session state
if 'show_add_form' not in st.session_state:
    st.session_state.show_add_form = False
if 'edit_task_id' not in st.session_state:
    st.session_state.edit_task_id = None
if 'selected_group' not in st.session_state:
    st.session_state.selected_group = 'All'
if 'selected_category' not in st.session_state:
    st.session_state.selected_category = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'HOME'
if 'navigation_config' not in st.session_state:
    st.session_state.navigation_config = load_config()
if 'app_settings' not in st.session_state:
    st.session_state.app_settings = load_settings()
# Persistent filter states
if 'search_term_home' not in st.session_state:
    st.session_state.search_term_home = ""
if 'status_filter_home' not in st.session_state:
    st.session_state.status_filter_home = []
if 'priority_filter_home' not in st.session_state:
    st.session_state.priority_filter_home = []
if 'search_term_group' not in st.session_state:
    st.session_state.search_term_group = ""
if 'status_filter_group' not in st.session_state:
    st.session_state.status_filter_group = []
if 'priority_filter_group' not in st.session_state:
    st.session_state.priority_filter_group = []

# Sidebar Navigation
with st.sidebar:
    st.markdown('<div class="nav-header">NAVIGATION</div>', unsafe_allow_html=True)
    
    # HOME button
    if st.button("HOME", key="home_btn", use_container_width=True):
        st.session_state.current_page = 'HOME'
        st.session_state.selected_group = None
        st.session_state.selected_category = None
        st.rerun()
    
    # DASHBOARD button
    if st.button("DASHBOARD", key="dashboard_btn", use_container_width=True):
        st.session_state.current_page = 'DASHBOARD'
        st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Dynamically create categories from configuration
    for idx, (category_name, subcategories) in enumerate(st.session_state.navigation_config.items()):
        # First category (IT Operations) is expanded by default
        is_expanded = (idx == 0)
        
        with st.expander(category_name, expanded=is_expanded):
            # Sub-category selection with radio buttons
            options = ["All"] + subcategories
            
            # Determine the selected index - ONLY for the currently selected category
            if st.session_state.selected_category == category_name:
                if st.session_state.selected_group in options:
                    selected_index = options.index(st.session_state.selected_group)
                else:
                    selected_index = 0
            else:
                # For non-selected categories, always show "All"
                selected_index = 0
            
            subcategory = st.radio(
                "Sub-Categories",
                options,
                index=selected_index,
                key=f"radio_{category_name}",
                label_visibility="collapsed"
            )
            
            # IMPORTANT: Read the actual current value from session state
            current_key = f"radio_{category_name}"
            if current_key in st.session_state:
                actual_value = st.session_state[current_key]
                
                # Check if THIS category's radio was just clicked
                # It was clicked if the value doesn't match what we expect for a non-selected category
                if category_name != st.session_state.selected_category:
                    # This is NOT the currently selected category
                    # If its radio value is NOT "All", user just clicked it
                    if actual_value != "All":
                        st.session_state.selected_group = actual_value
                        st.session_state.selected_category = category_name
                        st.session_state.current_page = 'GROUP'
                        st.rerun()
                else:
                    # This IS the currently selected category
                    # Update if the value changed
                    if actual_value != st.session_state.selected_group:
                        st.session_state.selected_group = actual_value
                        st.session_state.current_page = 'GROUP'
                        st.rerun()
    
    # Add minimal spacing before admin button
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ADMIN button at the bottom
    if st.button("ADMIN", key="admin_btn", use_container_width=True):
        st.session_state.current_page = 'ADMIN'
        st.rerun()

# Main content area
st.markdown('<div class="main-content">', unsafe_allow_html=True)

# Check for reminders and show notification banner
df_for_reminders = load_tasks()
reminders = check_reminders(df_for_reminders)
if reminders:
    st.markdown("---")
    if any(r['overdue'] for r in reminders):
        st.error(f"🔔 **{len(reminders)} Task Reminder(s)** - You have overdue reminders!")
    else:
        st.warning(f"🔔 **{len(reminders)} Task Reminder(s)** - Tasks need your attention today!")
    
    for reminder in reminders:
        status_emoji = "🔴" if reminder['overdue'] else "🟡"
        date_str = reminder['reminder_date'].strftime('%Y-%m-%d')
        st.write(f"{status_emoji} **Task #{reminder['id']}**: {reminder['name']} - Reminder: {date_str}")
    st.markdown("---")

# Show Add/Edit Task Form if triggered
if st.session_state.show_add_form:
    df = load_tasks()
    
    if st.session_state.edit_task_id:
        st.title("✏️ Edit Task")
        task_row = df[df['Task ID'] == st.session_state.edit_task_id].iloc[0]
        is_edit = True
    else:
        st.title("➕ Add New Task")
        task_row = None
        is_edit = False
    
    st.markdown("---")
    
    with st.form("task_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            task_name = st.text_input("Task Name*", value=task_row['Task Name'] if is_edit else "")
            description = st.text_area("Description", value=task_row['Description'] if is_edit else "")
            
            # Get all categories and subcategories
            all_categories = list(st.session_state.navigation_config.keys())
            
            # Pre-fill category and subcategory if coming from a specific page
            if st.session_state.selected_category and not is_edit:
                default_cat_idx = all_categories.index(st.session_state.selected_category)
                category = st.selectbox("Category*", all_categories, index=default_cat_idx)
            else:
                if is_edit:
                    default_cat_idx = all_categories.index(task_row['Category']) if task_row['Category'] in all_categories else 0
                    category = st.selectbox("Category*", all_categories, index=default_cat_idx)
                else:
                    category = st.selectbox("Category*", all_categories)
            
            # Subcategory based on selected category
            subcategories = st.session_state.navigation_config.get(category, [])
            if st.session_state.selected_group and st.session_state.selected_group != 'All' and not is_edit:
                default_subcat_idx = subcategories.index(st.session_state.selected_group) if st.session_state.selected_group in subcategories else 0
                subcategory = st.selectbox("Sub-Category*", subcategories, index=default_subcat_idx)
            else:
                if is_edit:
                    default_subcat_idx = subcategories.index(task_row['Sub-Category']) if task_row['Sub-Category'] in subcategories else 0
                    subcategory = st.selectbox("Sub-Category*", subcategories, index=default_subcat_idx)
                else:
                    subcategory = st.selectbox("Sub-Category*", subcategories)
            
            status = st.selectbox("Status*", ["To Do", "In Progress", "Done", "Waiting", "Cancelled"], 
                                 index=["To Do", "In Progress", "Done", "Waiting", "Cancelled"].index(task_row['Status']) if is_edit else 0)
            priority = st.selectbox("Priority*", ["Low", "Medium", "High", "Critical"],
                                   index=["Low", "Medium", "High", "Critical"].index(task_row['Priority']) if is_edit else 1)
        
        with col2:
            assigned_to = st.text_input("Assigned To", value=task_row['Assigned To'] if is_edit else "")
            due_date = st.date_input("Due Date", value=pd.to_datetime(task_row['Due Date']) if is_edit and pd.notna(task_row['Due Date']) else None)
            
            # Handle Reminder Date safely
            reminder_value = None
            if is_edit and pd.notna(task_row['Reminder Date']) and task_row['Reminder Date'] != "":
                try:
                    reminder_value = pd.to_datetime(task_row['Reminder Date']).date()
                except:
                    reminder_value = None
            
            reminder_date = st.date_input("🔔 Reminder Date (Optional)", value=reminder_value)
            
            task_project = st.text_input("Task-Project", value=task_row['Task-Project'] if is_edit else "")
            comments = st.text_area("Comments", value=task_row['Comments'] if is_edit else "")
            file_path = st.text_input("File Path", value=task_row['File'] if is_edit else "")
            url = st.text_input("URL", value=task_row['URL'] if is_edit else "")
        
        col_submit, col_cancel = st.columns([1, 4])
        with col_submit:
            submitted = st.form_submit_button("💾 Save Task")
        with col_cancel:
            cancelled = st.form_submit_button("❌ Cancel")
        
        if submitted:
            if task_name and category and subcategory:
                if is_edit:
                    # Update existing task
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Task Name'] = task_name
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Description'] = description
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Status'] = status
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Priority'] = priority
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Assigned To'] = assigned_to
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Due Date'] = due_date.strftime('%Y-%m-%d') if due_date else ""
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Reminder Date'] = reminder_date.strftime('%Y-%m-%d') if reminder_date else ""
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Category'] = category
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Sub-Category'] = subcategory
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Task-Project'] = task_project
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'Comments'] = comments
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'File'] = file_path
                    df.loc[df['Task ID'] == st.session_state.edit_task_id, 'URL'] = url
                    
                    if save_tasks(df):
                        st.success(f"Task {st.session_state.edit_task_id} updated successfully!")
                        st.session_state.show_add_form = False
                        st.session_state.edit_task_id = None
                        st.rerun()
                else:
                    # Add new task
                    new_task = {
                        'Task ID': get_next_task_id(df),
                        'Task Name': task_name,
                        'Description': description,
                        'Status': status,
                        'Priority': priority,
                        'Assigned To': assigned_to,
                        'Due Date': due_date.strftime('%Y-%m-%d') if due_date else "",
                        'Created Date': pd.Timestamp.now().strftime('%Y-%m-%d'),
                        'Category': category,
                        'Sub-Category': subcategory,
                        'Task-Project': task_project,
                        'Comments': comments,
                        'File': file_path,
                        'URL': url,
                        'Reminder Date': reminder_date.strftime('%Y-%m-%d') if reminder_date else ""
                    }
                    
                    df = pd.concat([df, pd.DataFrame([new_task])], ignore_index=True)
                    
                    if save_tasks(df):
                        st.success(f"Task {new_task['Task ID']} created successfully!")
                        st.session_state.show_add_form = False
                        st.rerun()
            else:
                st.error("Please fill in all required fields (marked with *)")
        
        if cancelled:
            st.session_state.show_add_form = False
            st.session_state.edit_task_id = None
            st.rerun()

# Show main content based on current page
elif st.session_state.current_page == 'HOME':
    st.title("📋 All Tasks")
    st.markdown("---")
    
    # Load and display all tasks
    df = load_tasks()
    
    if not df.empty and len(df) > 0:
        # Buttons at the top - all in one compact row with 8 items
        btn_col1, btn_col2, btn_col3, btn_col4, btn_col5, btn_col6, btn_col7, btn_col8 = st.columns([0.4, 0.4, 0.4, 0.4, 1.2, 1, 1, 1])
        with btn_col1:
            if st.button("➕", key="add_task_home_top", use_container_width=True, help="Add New Task"):
                st.session_state.show_add_form = True
                st.session_state.edit_task_id = None
                st.rerun()
        with btn_col2:
            task_id_input = st.number_input("ID", min_value=1, step=1, key="task_id_home_top", label_visibility="collapsed")
        with btn_col3:
            if st.button("✏️", key="edit_task_home_top", use_container_width=True, help="Edit Task"):
                if task_id_input in df['Task ID'].values:
                    st.session_state.show_add_form = True
                    st.session_state.edit_task_id = task_id_input
                    st.rerun()
                else:
                    st.error(f"Task ID {task_id_input} not found!")
        with btn_col4:
            if st.button("🗑️", key="delete_task_home_top", use_container_width=True, help="Delete Task"):
                if task_id_input in df['Task ID'].values:
                    df = df[df['Task ID'] != task_id_input]
                    if save_tasks(df):
                        st.success(f"Task {task_id_input} deleted!")
                        st.rerun()
                else:
                    st.error(f"Task ID {task_id_input} not found!")
        with btn_col5:
            search_term = st.text_input("🔍", 
                                       placeholder="Search...",
                                       value=st.session_state.search_term_home,
                                       key="search_input_home",
                                       label_visibility="collapsed")
            st.session_state.search_term_home = search_term
        with btn_col6:
            status_filter = st.multiselect("Status", 
                                          options=df['Status'].unique() if 'Status' in df.columns else [], 
                                          default=st.session_state.status_filter_home,
                                          key="status_input_home",
                                          label_visibility="collapsed",
                                          placeholder="Status")
            st.session_state.status_filter_home = status_filter
        with btn_col7:
            priority_filter = st.multiselect("Priority", 
                                            options=df['Priority'].unique() if 'Priority' in df.columns else [], 
                                            default=st.session_state.priority_filter_home,
                                            key="priority_input_home",
                                            label_visibility="collapsed",
                                            placeholder="Priority")
            st.session_state.priority_filter_home = priority_filter
        with btn_col8:
            project_filter = st.multiselect("Task-Project", 
                                           options=df['Task-Project'].unique() if 'Task-Project' in df.columns else [], 
                                           default=[],
                                           key="project_input_home",
                                           label_visibility="collapsed",
                                           placeholder="Task-Project")
        
        # Apply filters
        filtered_df = df.copy()
        if search_term and 'Task Name' in filtered_df.columns:
            filtered_df = filtered_df[
                filtered_df['Task Name'].str.contains(search_term, case=False, na=False) |
                filtered_df['Description'].str.contains(search_term, case=False, na=False) |
                filtered_df['Task-Project'].str.contains(search_term, case=False, na=False)
            ]
        if status_filter and 'Status' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['Status'].isin(status_filter)]
        if priority_filter and 'Priority' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['Priority'].isin(priority_filter)]
        if project_filter and 'Task-Project' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['Task-Project'].isin(project_filter)]
        
        # Reorder columns
        available_columns = [col for col in COLUMN_ORDER if col in filtered_df.columns]
        filtered_df = filtered_df[available_columns]
        
        # Show count on the left
        st.markdown(f"**{len(filtered_df)} of {len(df)} tasks**")
        
        # Display the dataframe as a table
        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True,
            column_config=COLUMN_CONFIG
        )
    else:
        st.info("👋 Welcome! Your task list is empty.")
        st.markdown("""
        **Getting Started:**
        1. Click the ➕ button below to add your first task
        2. Go to **ADMIN** to set up categories and sub-categories
        3. Start organizing your work!
        """)
        if st.button("➕ Add Your First Task", key="add_task_home_empty"):
            st.session_state.show_add_form = True
            st.session_state.edit_task_id = None
            st.rerun()

elif st.session_state.current_page == 'GROUP':
    # Load tasks
    df = load_tasks()
    
    if not df.empty:
        # Filter tasks based on category and sub-category
        if st.session_state.selected_group == 'All':
            # Show all tasks from the selected category
            filtered_df = df[df['Category'] == st.session_state.selected_category]
            st.title(f"📋 {st.session_state.selected_category} - All Tasks")
        else:
            # Show tasks from specific sub-category AND category
            filtered_df = df[
                (df['Category'] == st.session_state.selected_category) & 
                (df['Sub-Category'] == st.session_state.selected_group)
            ]
            st.title(f"📋 {st.session_state.selected_category} - {st.session_state.selected_group}")
        
        st.markdown("---")
        
        # Search and Filter section
        st.write("")  # Minimal spacing
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search_term = st.text_input("🔍 Search tasks", 
                                       placeholder="Search by name, description, project...", 
                                       value=st.session_state.search_term_group,
                                       key="search_input_group")
            st.session_state.search_term_group = search_term
        with col2:
            status_filter = st.multiselect("Status", 
                                          options=df['Status'].unique(), 
                                          default=st.session_state.status_filter_group,
                                          key="status_input_group")
            st.session_state.status_filter_group = status_filter
        with col3:
            priority_filter = st.multiselect("Priority", 
                                            options=df['Priority'].unique(), 
                                            default=st.session_state.priority_filter_group,
                                            key="priority_input_group")
            st.session_state.priority_filter_group = priority_filter
        
        # Apply additional filters
        display_df = filtered_df.copy()
        if search_term:
            display_df = display_df[
                display_df['Task Name'].str.contains(search_term, case=False, na=False) |
                display_df['Description'].str.contains(search_term, case=False, na=False) |
                display_df['Task-Project'].str.contains(search_term, case=False, na=False)
            ]
        if status_filter:
            display_df = display_df[display_df['Status'].isin(status_filter)]
        if priority_filter:
            display_df = display_df[display_df['Priority'].isin(priority_filter)]
        
        if not display_df.empty:
            # Reorder columns and hide Category/Sub-Category for group pages
            columns_to_show = [col for col in COLUMN_ORDER if col not in ['Category', 'Sub-Category']]
            display_df = display_df[columns_to_show]
            
            # Show count as text only
            st.markdown(f"**Showing {len(display_df)} of {len(filtered_df)} tasks**")
            
            # Add New Task button
            col_btn1, col_btn2, col_btn3, col_btn4 = st.columns([1, 1, 1, 3])
            with col_btn1:
                if st.button("➕ Add New Task", key="add_task_group"):
                    st.session_state.show_add_form = True
                    st.session_state.edit_task_id = None
                    st.rerun()
            
            # Display the filtered dataframe
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config=COLUMN_CONFIG
            )
            
            # Task management section
            st.markdown("### Task Actions")
            task_col1, task_col2, task_col3 = st.columns([1, 1, 1])
            with task_col1:
                task_id_to_edit = st.number_input("Task ID", min_value=1, step=1, key="task_id_group")
            with task_col2:
                if st.button("✏️ Edit Task", key="edit_task_group", use_container_width=True):
                    if task_id_to_edit in df['Task ID'].values:
                        st.session_state.show_add_form = True
                        st.session_state.edit_task_id = task_id_to_edit
                        st.rerun()
                    else:
                        st.error(f"Task ID {task_id_to_edit} not found!")
            with task_col3:
                if st.button("🗑️ Delete Task", key="delete_task_group", use_container_width=True):
                    if task_id_to_edit in df['Task ID'].values:
                        df = df[df['Task ID'] != task_id_to_edit]
                        if save_tasks(df):
                            st.success(f"Task {task_id_to_edit} deleted!")
                            st.rerun()
                    else:
                        st.error(f"Task ID {task_id_to_edit} not found!")
        else:
            if st.session_state.selected_group == 'All':
                st.warning(f"No tasks found for category: {st.session_state.selected_category}")
            else:
                st.warning(f"No tasks found for: {st.session_state.selected_category} > {st.session_state.selected_group}")
            
            # Add New Task button even when no tasks
            if st.button("➕ Add New Task", key="add_task_group_empty"):
                st.session_state.show_add_form = True
                st.session_state.edit_task_id = None
                st.rerun()
    else:
        st.title(f"📋 {st.session_state.selected_category} - {st.session_state.selected_group}")
        st.markdown("---")
        st.warning("No tasks found. Please check if tasks_database.csv exists and has data.")

elif st.session_state.current_page == 'DASHBOARD':
    st.title("📊 Dashboard")
    st.markdown("---")
    
    # Load tasks
    df = load_tasks()
    
    if not df.empty:
        # Summary metrics at the top
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Tasks", len(df))
        with col2:
            in_progress = len(df[df['Status'] == 'In Progress'])
            st.metric("In Progress", in_progress)
        with col3:
            completed = len(df[df['Status'] == 'Done'])
            st.metric("Completed", completed)
        with col4:
            high_priority = len(df[df['Priority'] == 'High']) + len(df[df['Priority'] == 'Critical'])
            st.metric("High/Critical", high_priority)
        
        st.markdown("---")
        
        # Chart selection
        chart_type = st.selectbox("Select View", 
                                  ["By Status", "By Priority", "By Category", "By Sub-Category", "By Assigned To"])
        
        # Create two columns for charts
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.subheader("📊 Distribution (Pie Chart)")
            
            if chart_type == "By Status":
                status_counts = df['Status'].value_counts()
                fig_pie = px.pie(values=status_counts.values, 
                                names=status_counts.index,
                                title="Tasks by Status",
                                color_discrete_sequence=px.colors.qualitative.Set3)
            elif chart_type == "By Priority":
                priority_counts = df['Priority'].value_counts()
                fig_pie = px.pie(values=priority_counts.values, 
                                names=priority_counts.index,
                                title="Tasks by Priority",
                                color_discrete_sequence=px.colors.qualitative.Pastel)
            elif chart_type == "By Category":
                category_counts = df['Category'].value_counts()
                fig_pie = px.pie(values=category_counts.values, 
                                names=category_counts.index,
                                title="Tasks by Category",
                                color_discrete_sequence=px.colors.qualitative.Bold)
            elif chart_type == "By Sub-Category":
                subcat_counts = df['Sub-Category'].value_counts()
                fig_pie = px.pie(values=subcat_counts.values, 
                                names=subcat_counts.index,
                                title="Tasks by Sub-Category",
                                color_discrete_sequence=px.colors.qualitative.Vivid)
            else:  # By Assigned To
                assigned_counts = df['Assigned To'].value_counts()
                fig_pie = px.pie(values=assigned_counts.values, 
                                names=assigned_counts.index,
                                title="Tasks by Assigned To",
                                color_discrete_sequence=px.colors.qualitative.Safe)
            
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col_right:
            st.subheader("📈 Count (Bar Chart)")
            
            if chart_type == "By Status":
                status_counts = df['Status'].value_counts().sort_values(ascending=True)
                fig_bar = px.bar(x=status_counts.values, 
                                y=status_counts.index,
                                orientation='h',
                                title="Task Count by Status",
                                labels={'x': 'Number of Tasks', 'y': 'Status'},
                                color=status_counts.values,
                                color_continuous_scale='Blues')
            elif chart_type == "By Priority":
                priority_counts = df['Priority'].value_counts().sort_values(ascending=True)
                fig_bar = px.bar(x=priority_counts.values, 
                                y=priority_counts.index,
                                orientation='h',
                                title="Task Count by Priority",
                                labels={'x': 'Number of Tasks', 'y': 'Priority'},
                                color=priority_counts.values,
                                color_continuous_scale='Reds')
            elif chart_type == "By Category":
                category_counts = df['Category'].value_counts().sort_values(ascending=True)
                fig_bar = px.bar(x=category_counts.values, 
                                y=category_counts.index,
                                orientation='h',
                                title="Task Count by Category",
                                labels={'x': 'Number of Tasks', 'y': 'Category'},
                                color=category_counts.values,
                                color_continuous_scale='Greens')
            elif chart_type == "By Sub-Category":
                subcat_counts = df['Sub-Category'].value_counts().sort_values(ascending=True)
                fig_bar = px.bar(x=subcat_counts.values, 
                                y=subcat_counts.index,
                                orientation='h',
                                title="Task Count by Sub-Category",
                                labels={'x': 'Number of Tasks', 'y': 'Sub-Category'},
                                color=subcat_counts.values,
                                color_continuous_scale='Purples')
            else:  # By Assigned To
                assigned_counts = df['Assigned To'].value_counts().sort_values(ascending=True)
                fig_bar = px.bar(x=assigned_counts.values, 
                                y=assigned_counts.index,
                                orientation='h',
                                title="Task Count by Assigned To",
                                labels={'x': 'Number of Tasks', 'y': 'Person'},
                                color=assigned_counts.values,
                                color_continuous_scale='Oranges')
            
            fig_bar.update_layout(showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        st.markdown("---")
        
        # Additional insights
        st.subheader("📋 Quick Insights")
        
        insight_col1, insight_col2, insight_col3 = st.columns(3)
        
        with insight_col1:
            st.markdown("**Top 5 Projects by Task Count**")
            top_projects = df['Task-Project'].value_counts().head(5)
            for project, count in top_projects.items():
                st.write(f"• {project}: {count} tasks")
        
        with insight_col2:
            st.markdown("**Status Breakdown**")
            status_breakdown = df['Status'].value_counts()
            for status, count in status_breakdown.items():
                percentage = (count / len(df)) * 100
                st.write(f"• {status}: {count} ({percentage:.1f}%)")
        
        with insight_col3:
            st.markdown("**Upcoming Due Dates**")
            today = pd.Timestamp.now().date()
            df_with_dates = df[df['Due Date'].notna() & (df['Due Date'] != "")]
            if not df_with_dates.empty:
                df_with_dates['Due Date Parsed'] = pd.to_datetime(df_with_dates['Due Date'])
                upcoming = df_with_dates[df_with_dates['Due Date Parsed'] >= pd.Timestamp(today)]
                upcoming = upcoming.sort_values('Due Date Parsed').head(5)
                for _, row in upcoming.iterrows():
                    st.write(f"• Task #{row['Task ID']}: {row['Due Date']}")
            else:
                st.write("No upcoming due dates")
        
    else:
        st.warning("No tasks available to display dashboard. Please add some tasks first!")

elif st.session_state.current_page == 'ADMIN':
    st.title("⚙️ Admin Configuration")
    st.markdown("---")
    
    # Create tabs for better organization
    tab1, tab2, tab3 = st.tabs(["General Settings", "Navigation Menu", "Add New Category"])
    
    with tab1:
        st.markdown("### General Settings")
        st.info("Customize your app settings below. Changes are saved automatically.")
        
        settings = st.session_state.app_settings.copy()
        
        # Theme selection
        st.markdown("#### 🎨 Theme")
        theme = st.radio(
            "Select Theme",
            options=["Dark Mode", "Light Mode"],
            index=0 if settings.get("theme", "dark") == "dark" else 1,
            horizontal=True
        )
        settings["theme"] = "dark" if theme == "Dark Mode" else "light"
        
        st.markdown("---")
        
        # Date format
        st.markdown("#### 📅 Date Format")
        date_format = st.selectbox(
            "Choose date format",
            options=["YYYY-MM-DD", "DD-MM-YYYY", "MM-DD-YYYY"],
            index=["YYYY-MM-DD", "DD-MM-YYYY", "MM-DD-YYYY"].index(settings.get("date_format", "YYYY-MM-DD"))
        )
        settings["date_format"] = date_format
        
        st.markdown("---")
        
        # Compact view
        st.markdown("#### 📐 Display Options")
        compact_view = st.checkbox(
            "Enable Compact View (reduce spacing)",
            value=settings.get("compact_view", False)
        )
        settings["compact_view"] = compact_view
        
        st.markdown("---")
        
        # Save settings
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("💾 Save Settings", use_container_width=True):
                st.session_state.app_settings = settings
                save_settings(settings)
                st.success("✅ Settings saved! Please restart the app (Ctrl+C and run again) to apply theme changes.")
                st.info("💡 The app will create/update `.streamlit/config.toml` automatically.")
        with col2:
            if st.button("🔄 Reset to Defaults", use_container_width=True):
                st.session_state.app_settings = DEFAULT_SETTINGS.copy()
                save_settings(DEFAULT_SETTINGS)
                st.success("Settings reset to defaults! Please restart the app.")
                st.rerun()
        
        st.markdown("---")
        st.markdown("#### ℹ️ Settings Info")
        st.info(f"""
        **Current Settings:**
        - Theme: {settings['theme'].title()}
        - Date Format: {settings['date_format']}
        - Compact View: {'Enabled' if settings['compact_view'] else 'Disabled'}
        """)
    
    with tab2:
        st.markdown("### Navigation Menu Configuration")
        st.info("Configure your Categories and Sub-Categories below. Changes are saved automatically.")
        
        # Edit existing categories
        config = st.session_state.navigation_config.copy()
        
        for category_name in list(config.keys()):
            st.markdown(f"#### {category_name}")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                # Show current sub-categories
                st.write("**Sub-Categories:**")
                for i, subcategory in enumerate(config[category_name]):
                    item_col1, item_col2 = st.columns([4, 1])
                    with item_col1:
                        st.write(f"• {subcategory}")
                    with item_col2:
                        if st.button("❌", key=f"delete_{category_name}_{i}"):
                            config[category_name].pop(i)
                            st.session_state.navigation_config = config
                            save_config(config)
                            st.rerun()
                
                # Add new sub-category to this category
                new_subcategory = st.text_input(
                    "Add new sub-category:",
                    key=f"new_subcategory_{category_name}",
                    placeholder="Enter sub-category name"
                )
                
                if st.button(f"➕ Add Sub-Category", key=f"add_subcategory_{category_name}"):
                    if new_subcategory and new_subcategory not in config[category_name]:
                        config[category_name].append(new_subcategory)
                        st.session_state.navigation_config = config
                        save_config(config)
                        st.success(f"Added '{new_subcategory}' to {category_name}")
                        st.rerun()
                    elif new_subcategory in config[category_name]:
                        st.warning("Sub-Category already exists!")
            
            with col2:
                # Delete entire category
                st.write("**Actions:**")
                if st.button("🗑️ Delete Category", key=f"delete_category_{category_name}"):
                    del config[category_name]
                    st.session_state.navigation_config = config
                    save_config(config)
                    st.success(f"Deleted category: {category_name}")
                    st.rerun()
            
            st.markdown("---")
    
    with tab3:
        # Add new category
        st.markdown("#### Create New Category")
        
        new_category_name = st.text_input(
            "Category Name:",
            placeholder="e.g., Project Management"
        )
        
        new_subcategories = st.text_area(
            "Sub-Categories (one per line):",
            placeholder="Sub-Category 1\nSub-Category 2\nSub-Category 3"
        )
        
        if st.button("➕ Create Category"):
            if new_category_name and new_subcategories:
                if new_category_name not in config:
                    subcats = [item.strip() for item in new_subcategories.split('\n') if item.strip()]
                    config[new_category_name] = subcats
                    st.session_state.navigation_config = config
                    save_config(config)
                    st.success(f"Created new category: {new_category_name}")
                    st.rerun()
                else:
                    st.warning("Category already exists!")
            else:
                st.warning("Please fill in both category name and sub-categories!")
        
        st.markdown("---")
        
        # Reset to default configuration
        if st.button("🔄 Reset Navigation to Default"):
            st.session_state.navigation_config = DEFAULT_CONFIG.copy()
            save_config(DEFAULT_CONFIG)
            st.success("Navigation reset to default!")
            st.rerun()

st.markdown('</div>', unsafe_allow_html=True)