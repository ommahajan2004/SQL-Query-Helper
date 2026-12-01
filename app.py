
import streamlit as st
import pandas as pd

from src.database import initialize_database
from src.dataset_manager import load_dataset, import_dataset
from src.query_engine import execute_query
from src.ai_assistant import generate_sql
from src.schema_manager import get_tables, get_table_schema
from src.data_profiler import profile_dataset
from src.export_manager import export_query_results

from src.saved_query_manager import (
    save_query,
    get_saved_queries,
    get_saved_query,
    delete_saved_query
)

from src.history_manager import (
    get_query_history,
    clear_query_history
)


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="SQL Query Helper",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -----------------------------------------
# CUSTOM UI STYLING
# -----------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #111827;
        color: #F9FAFB;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: #111827;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child {
        background-color: #0B1220;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid #263449;
    }

    [data-testid="stSidebar"] h1 {
        color: #F9FAFB;
        font-size: 1.5rem;
        font-weight: 750;
    }

    [data-testid="stSidebar"] label {
        color: #CBD5E1 !important;
        font-weight: 500;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #CBD5E1;
    }

    h1 {
        color: #F9FAFB !important;
        font-weight: 750 !important;
        letter-spacing: -0.8px;
    }

    h2 {
        color: #F9FAFB !important;
        font-weight: 700 !important;
    }

    h3 {
        color: #E2E8F0 !important;
        font-weight: 650 !important;
    }

    p {
        color: #CBD5E1;
    }

    hr {
        border-color: #334155 !important;
    }

    [data-testid="stMetric"] {
        background-color: #1F2937;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px 20px;
        transition: all 0.2s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: #3B82F6;
        transform: translateY(-2px);
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-weight: 750;
    }

    [data-testid="stMetricDelta"] {
        color: #34D399 !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 8px;
        border: 1px solid #3B82F6;
        background-color: #2563EB;
        color: #FFFFFF;
        font-weight: 600;
        padding: 0.55rem 1.1rem;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background-color: #1D4ED8;
        border-color: #60A5FA;
        color: #FFFFFF;
        transform: translateY(-1px);
    }

    .stButton > button:focus,
    .stDownloadButton > button:focus {
        box-shadow: 0 0 0 2px #60A5FA;
    }

    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] > div,
    .stTextArea textarea {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }

    .stTextInput input:focus,
    .stTextArea textarea:focus {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 1px #3B82F6 !important;
    }

    .stTextArea textarea {
        font-family: Consolas, Monaco, monospace !important;
        font-size: 14px !important;
        line-height: 1.6 !important;
        padding: 14px !important;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 10px;
        overflow: hidden;
    }

    [data-testid="stExpander"] {
        background-color: #1F2937;
        border: 1px solid #334155;
        border-radius: 10px;
        margin-bottom: 10px;
    }

    [data-testid="stExpander"] summary {
        color: #F8FAFC !important;
        font-weight: 600;
    }

    [data-testid="stFileUploader"] {
        background-color: #1F2937;
        border: 1px dashed #475569;
        border-radius: 12px;
        padding: 15px;
    }

    [data-testid="stFileUploader"] section {
        background-color: #1F2937;
    }

    [data-testid="stAlert"] {
        border-radius: 9px;
    }

    [data-testid="stCode"] {
        border: 1px solid #334155;
        border-radius: 9px;
    }

    .stCaption {
        color: #94A3B8 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 8px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        background-color: #111827;
        border: 1px solid #1E293B;
        border-radius: 8px;
        padding: 9px 12px;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #1E293B;
        border-color: #3B82F6;
    }

    ::-webkit-scrollbar {
        width: 9px;
        height: 9px;
    }

    ::-webkit-scrollbar-track {
        background: #111827;
    }

    ::-webkit-scrollbar-thumb {
        background: #475569;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #64748B;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# -----------------------------------------
# INITIALIZE DATABASE
# -----------------------------------------

initialize_database()


# -----------------------------------------
# SESSION STATE
# -----------------------------------------

if "sql_query_input" not in st.session_state:
    st.session_state["sql_query_input"] = (
        "SELECT * FROM sales_data LIMIT 10;"
    )


# -----------------------------------------
# LOAD SAVED QUERY CALLBACK
# -----------------------------------------

def load_query_into_editor(sql_query):

    st.session_state["sql_query_input"] = sql_query
    st.session_state["page"] = "SQL Query Editor"


# -----------------------------------------
# APPLICATION HEADER
# -----------------------------------------

st.title("🗄️ SQL Query Helper")

st.markdown(
    """
    ### A Practical SQL Workspace for Data Analysts

    Upload datasets, execute SQL queries, explore schemas,
    profile data, and export query results — all in one place.
    """
)

st.divider()


# -----------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------

st.sidebar.title("🗄️ SQL Workspace")

st.sidebar.caption("YOUR DATA ANALYTICS WORKSPACE")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Dataset",
        "SQL Query Editor",
        "Schema Explorer",
        "Data Profiler",
        "Saved Queries",
        "Query History",
        "AI SQL Assistant"
    ],
    key="page",
    index=0
)

st.sidebar.divider()

st.sidebar.markdown(
    """
    **SQL Query Helper**

    <small style="color:#94A3B8;">
    A Practical SQL Workspace for Data Analysts
    </small>
    """,
    unsafe_allow_html=True
)


# -----------------------------------------
# DASHBOARD
# -----------------------------------------

if page == "Dashboard":

    st.header("📊 Dashboard")

    st.caption(
        "Monitor your datasets, saved queries, and SQL activity."
    )

    tables = get_tables()
    saved_queries = get_saved_queries()
    query_history = get_query_history()

    total_tables = len(tables)
    total_rows = sum(table["row_count"] for table in tables)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📁 Imported Tables", total_tables)

    with col2:
        st.metric("📊 Total Rows", total_rows)

    with col3:
        st.metric("💾 Saved Queries", len(saved_queries))

    with col4:
        st.metric("⚡ Executed Queries", len(query_history))

    st.divider()

    st.subheader("📂 Imported Datasets")

    if tables:

        st.dataframe(
            tables,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No datasets imported yet. Upload your first dataset to get started."
        )


# -----------------------------------------
# UPLOAD DATASET
# -----------------------------------------

elif page == "Upload Dataset":

    st.header("📁 Upload Dataset")

    st.caption(
        "Import CSV or Excel datasets into your SQL Workspace."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file is not None:

        try:

            df = load_dataset(
                uploaded_file,
                uploaded_file.name
            )

            st.success("File uploaded successfully!")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Rows", len(df))

            with col2:
                st.metric("Total Columns", len(df.columns))

            st.subheader("👀 Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("🗄️ Import into SQL Workspace")

            table_name = st.text_input(
                "Enter a table name",
                value="uploaded_data"
            )

            if st.button("Import Dataset", type="primary"):

                try:

                    result = import_dataset(
                        df,
                        table_name,
                        uploaded_file.name
                    )

                    st.success(
                        f"Dataset '{result['table_name']}' imported successfully!"
                    )

                    st.write(
                        f"Rows imported: {result['row_count']}"
                    )

                    st.write(
                        f"Columns imported: {result['column_count']}"
                    )

                except Exception as error:

                    st.error(str(error))

        except Exception as error:

            st.error(f"Unable to load dataset: {error}")


# -----------------------------------------
# SQL QUERY EDITOR
# -----------------------------------------

elif page == "SQL Query Editor":

    st.header("⌨️ SQL Query Editor")

    st.caption(
        "Write, execute, and export SQL query results."
    )

    st.divider()

    tables = get_tables()

    st.subheader("📂 Available Tables")

    if tables:

        for table in tables:
            st.write(f"🗄️ **{table['table_name']}**")

    else:

        st.warning("No tables available. Upload a dataset first.")

    st.divider()

    st.subheader("✍️ Write Your SQL Query")

    sql_query = st.text_area(
        "SQL Query",
        height=200,
        key="sql_query_input",
        placeholder="Write your SQL query here..."
    )

    if st.button("▶️ Execute Query", type="primary"):

        if not sql_query.strip():

            st.warning("Please enter a SQL query.")

        else:

            try:

                with st.spinner("Executing SQL query..."):

                    result = execute_query(sql_query)

                st.success("Query executed successfully!")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Rows Returned", result["row_count"])

                with col2:
                    st.metric("Columns Returned", len(result["columns"]))

                st.subheader("📊 Query Results")

                if result["columns"]:

                    st.dataframe(
                        result["rows"],
                        use_container_width=True,
                        hide_index=True
                    )

                    st.divider()

                    st.subheader("📥 Export Query Results")

                    export_col1, export_col2 = st.columns(2)

                    with export_col1:

                        csv_path = export_query_results(
                            result,
                            "outputs/query_results.csv",
                            "csv"
                        )

                        with open(csv_path, "rb") as file:
                            csv_data = file.read()

                        st.download_button(
                            "📄 Download CSV",
                            data=csv_data,
                            file_name="query_results.csv",
                            mime="text/csv",
                            on_click="ignore"
                        )

                    with export_col2:

                        excel_path = export_query_results(
                            result,
                            "outputs/query_results.xlsx",
                            "excel"
                        )

                        with open(excel_path, "rb") as file:
                            excel_data = file.read()

                        st.download_button(
                            "📊 Download Excel",
                            data=excel_data,
                            file_name="query_results.xlsx",
                            mime=(
                                "application/vnd.openxmlformats-officedocument."
                                "spreadsheetml.sheet"
                            ),
                            on_click="ignore"
                        )

                else:

                    st.info("The query returned no tabular results.")

            except Exception as error:

                st.error(f"Query execution failed: {error}")

    # Save Query

    st.divider()

    st.subheader("💾 Save SQL Query")

    query_name = st.text_input(
        "Enter a name for this query",
        placeholder="Example: Monthly Sales Analysis"
    )

    if st.button("💾 Save Query"):

        try:

            save_query(
                query_name,
                sql_query
            )

            st.success(
                f"Query '{query_name.strip()}' saved successfully!"
            )

        except Exception as error:

            st.error(str(error))


# -----------------------------------------
# SCHEMA EXPLORER
# -----------------------------------------

elif page == "Schema Explorer":

    st.header("🗂️ Schema Explorer")

    st.caption(
        "Explore the structure and properties of your database tables."
    )

    st.divider()

    tables = get_tables()

    if tables:

        table_names = [
            table["table_name"]
            for table in tables
        ]

        selected_table = st.selectbox(
            "Select a table",
            table_names
        )

        schema = get_table_schema(selected_table)

        st.subheader(f"📋 Table: {selected_table}")

        st.success(
            f"Found {len(schema)} columns in this table."
        )

        # Convert Boolean values into readable Yes / No labels.
        # This is only for display; database constraints remain unchanged.

        display_schema = [
            {
                **column,
                "primary_key": (
                    "Yes" if column["primary_key"] else "No"
                ),
                "not_null": (
                    "Yes" if column["not_null"] else "No"
                )
            }
            for column in schema
        ]

        st.dataframe(
            display_schema,
            use_container_width=True,
            hide_index=True
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Columns", len(schema))

        with col2:
            st.metric(
                "Primary Keys",
                sum(column["primary_key"] for column in schema)
            )

        with col3:
            st.metric(
                "NOT NULL Columns",
                sum(column["not_null"] for column in schema)
            )

    else:

        st.info("No imported tables found.")


# -----------------------------------------
# DATA PROFILER
# -----------------------------------------

elif page == "Data Profiler":

    st.header("📈 Data Profiler")

    st.caption(
        "Analyze missing values, duplicates, unique values, "
        "and numerical statistics."
    )

    st.divider()

    tables = get_tables()

    if tables:

        table_names = [
            table["table_name"]
            for table in tables
        ]

        selected_table = st.selectbox(
            "Select a dataset to profile",
            table_names
        )

        try:

            profile = profile_dataset(selected_table)

            # -----------------------------------------
            # DATASET OVERVIEW
            # -----------------------------------------

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Rows", profile["total_rows"])

            with col2:
                st.metric("Total Columns", profile["total_columns"])

            with col3:
                st.metric("Duplicate Rows", profile["duplicate_rows"])

            st.divider()

            # Convert column profiles into a DataFrame
            columns_df = pd.DataFrame(profile["columns"])

            # -----------------------------------------
            # MISSING VALUES CHART
            # -----------------------------------------

            st.subheader("📉 Missing Values by Column")

            total_missing = columns_df["missing_values"].sum()

            if total_missing > 0:

                missing_chart = columns_df[
                    ["column_name", "missing_values"]
                ].set_index("column_name")

                st.bar_chart(
                    missing_chart,
                    use_container_width=True
                )

                st.caption(
                    "Shows the number of missing values in each column."
                )

            else:

                st.success(
                    "Excellent! No missing values found in this dataset."
                )

            # -----------------------------------------
            # UNIQUE VALUES CHART
            # -----------------------------------------

            st.subheader("🔢 Unique Values by Column")

            unique_chart = columns_df[
                ["column_name", "unique_values"]
            ].set_index("column_name")

            st.bar_chart(
                unique_chart,
                use_container_width=True
            )

            st.caption(
                "Shows the number of distinct non-missing values in each column."
            )

            st.divider()

            # -----------------------------------------
            # NUMERIC COLUMN STATISTICS
            # -----------------------------------------

            st.subheader("📊 Numerical Column Statistics")

            numeric_columns = [
                column
                for column in profile["columns"]
                if "minimum" in column
                and "maximum" in column
                and "average" in column
            ]

            if numeric_columns:

                numeric_chart_data = pd.DataFrame(
                    [
                        {
                            "column_name": column["column_name"],
                            "Minimum": column["minimum"],
                            "Maximum": column["maximum"],
                            "Average": column["average"]
                        }
                        for column in numeric_columns
                    ]
                )

                numeric_chart_data = numeric_chart_data.set_index(
                    "column_name"
                )

                if numeric_chart_data.notna().any().any():

                    st.bar_chart(
                        numeric_chart_data,
                        use_container_width=True
                    )

                    st.caption(
                        "Compares minimum, maximum, and average values "
                        "for numeric columns. Values may have different scales."
                    )

                else:

                    st.info(
                        "Numeric columns were found, but they contain "
                        "no available values for statistical visualization."
                    )

            else:

                st.info(
                    "No numerical columns are available in this dataset."
                )

            st.divider()

            # -----------------------------------------
            # COLUMN STATISTICS TABLE
            # -----------------------------------------

            st.subheader("🔍 Column Statistics")

            st.dataframe(
                profile["columns"],
                use_container_width=True,
                hide_index=True
            )

        except Exception as error:

            st.error(f"Unable to profile dataset: {error}")

    else:

        st.info("No imported datasets found.")


# -----------------------------------------
# SAVED QUERIES
# -----------------------------------------

elif page == "Saved Queries":

    st.header("💾 Saved Queries")

    st.caption(
        "Save, view, load, and manage your SQL queries."
    )

    st.divider()

    saved_queries = get_saved_queries()

    if saved_queries:

        st.success(
            f"You have {len(saved_queries)} saved queries."
        )

        query_names = [
            query["query_name"]
            for query in saved_queries
        ]

        selected_name = st.selectbox(
            "Select a saved query",
            query_names
        )

        selected_query = get_saved_query(selected_name)

        st.subheader(f"📝 {selected_query['query_name']}")

        st.text_area(
            "Saved SQL Query",
            value=selected_query["sql_query"],
            height=180,
            disabled=True
        )

        st.caption(
            f"Created at: {selected_query['created_at']}"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.button(
                "📥 Load into SQL Editor",
                type="primary",
                on_click=load_query_into_editor,
                args=(selected_query["sql_query"],)
            )

        with col2:

            if st.button("🗑️ Delete Query"):

                try:

                    delete_saved_query(selected_name)

                    st.success(
                        f"Query '{selected_name}' deleted successfully!"
                    )

                    st.rerun()

                except Exception as error:

                    st.error(str(error))

    else:

        st.info(
            "No saved queries yet. "
            "Go to SQL Query Editor to save your first query."
        )


# -----------------------------------------
# QUERY HISTORY
# -----------------------------------------

elif page == "Query History":

    st.header("🕒 Query History")

    st.caption(
        "Review previously executed SQL queries, their status, "
        "and execution performance."
    )

    st.divider()

    history = get_query_history()

    if history:

        total_queries = len(history)

        successful_queries = sum(
            item["execution_status"] == "Success"
            for item in history
        )

        failed_queries = sum(
            item["execution_status"] == "Failed"
            for item in history
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Executions",
                total_queries
            )

        with col2:
            st.metric(
                "Successful Queries",
                successful_queries
            )

        with col3:
            st.metric(
                "Failed Queries",
                failed_queries
            )

        st.divider()

        st.subheader("📋 Execution Records")

        for index, item in enumerate(history, start=1):

            status = item["execution_status"]

            if status == "Success":
                status_icon = "✅"
            else:
                status_icon = "❌"

            with st.expander(
                f"{status_icon} Query #{item['id']} — {status}"
            ):

                st.markdown("**SQL Query**")

                st.code(
                    item["sql_query"],
                    language="sql"
                )

                col1, col2 = st.columns(2)

                with col1:

                    execution_time = item["execution_time"]

                    if execution_time is not None:

                        st.metric(
                            "Execution Time",
                            f"{execution_time:.6f} seconds"
                        )

                    else:

                        st.metric(
                            "Execution Time",
                            "Not available"
                        )

                with col2:

                    st.write("**Executed At**")

                    st.write(item["executed_at"])

                if status == "Failed" and item["error_message"]:

                    st.error(
                        f"Error: {item['error_message']}"
                    )

        st.divider()

        st.subheader("🗑️ Manage Query History")

        if st.button(
            "Clear All Query History",
            type="secondary"
        ):

            try:

                clear_query_history()

                st.success(
                    "Query history cleared successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to clear query history: {error}"
                )

    else:

        st.info(
            "No query history available yet. "
            "Execute a SQL query to see its history here."
        )

# -----------------------------------------
# AI SQL ASSISTANT
# -----------------------------------------

elif page == "AI SQL Assistant":

    st.header("🤖 AI SQL Assistant")

    st.caption(
        "Ask questions about your uploaded datasets "
        "and generate SQL queries using AI."
    )

    st.divider()

    # Initialize chat history
    if "ai_chat_history" not in st.session_state:
        st.session_state["ai_chat_history"] = []

    # -----------------------------------------
    # RETRIEVE DATABASE SCHEMA
    # -----------------------------------------

    try:

        tables = get_tables()

        schema_context = []

        for table in tables:

            table_name = table["table_name"]

            schema_context.append({
                "table_name": table_name,
                "columns": get_table_schema(table_name)
            })

    except Exception as error:

        st.error(
            f"Unable to retrieve database schema: {error}"
        )

        schema_context = []

    # -----------------------------------------
    # CHECK AVAILABLE DATASETS
    # -----------------------------------------

    if not schema_context:

        st.info(
            "Please upload a dataset first before using "
            "the AI SQL Assistant."
        )

    else:

        st.success(
            f"Connected to {len(schema_context)} uploaded table(s)."
        )

        # Display available database schema
        with st.expander("View Available Database Schema"):

            for table in schema_context:

                st.markdown(
                    f"**Table: {table['table_name']}**"
                )

                st.dataframe(
                    table["columns"],
                    use_container_width=True,
                    hide_index=True
                )

        st.divider()

        # -----------------------------------------
        # RETRIEVE GEMINI API KEY
        # -----------------------------------------

        try:

            api_key = st.secrets["GEMINI_API_KEY"]

        except Exception:

            api_key = None

        if not api_key:

            st.warning(
                "Gemini API key is not configured. "
                "Please configure GEMINI_API_KEY in "
                "Streamlit Secrets."
            )

        # -----------------------------------------
        # DISPLAY PREVIOUS CONVERSATION
        # -----------------------------------------

        for index, message in enumerate(
            st.session_state["ai_chat_history"]
        ):

            with st.chat_message(message["role"]):

                if message["role"] == "user":

                    st.markdown(message["content"])

                else:

                    # Display error responses safely
                    if message.get("error"):

                        st.error(message["error"])

                    # Display successful AI responses
                    else:

                        st.markdown("**Generated SQL**")

                        st.code(
                            message["sql"],
                            language="sql"
                        )

                        st.markdown("**Explanation**")

                        st.write(message["explanation"])

                        # Load SQL into the existing SQL Editor
                        st.button(
                            "Use in SQL Editor",
                            key=f"use_ai_sql_{index}",
                            on_click=load_query_into_editor,
                            args=(message["sql"],)
                        )

        # -----------------------------------------
        # CHAT INPUT
        # -----------------------------------------

        question = st.chat_input(
            "Ask a question about your uploaded data..."
        )

        if question:

            # Save user question
            st.session_state["ai_chat_history"].append({
                "role": "user",
                "content": question
            })

            # Check API key
            if not api_key:

                st.session_state["ai_chat_history"].append({
                    "role": "assistant",
                    "error": (
                        "Gemini API key is missing. "
                        "Please configure it in Streamlit Secrets."
                    )
                })

            else:

                # Generate SQL using Gemini
                with st.spinner("Generating SQL with Gemini..."):

                    try:

                        result = generate_sql(
                            question,
                            schema_context,
                            api_key
                        )

                        # Save successful response
                        st.session_state["ai_chat_history"].append({
                            "role": "assistant",
                            "sql": result["sql"],
                            "explanation": result["explanation"]
                        })

                    except Exception as error:

                        # Save error response without SQL fields
                        st.session_state["ai_chat_history"].append({
                            "role": "assistant",
                            "error": str(error)
                        })

            st.rerun()

        # -----------------------------------------
        # CLEAR CHAT HISTORY
        # -----------------------------------------

        if st.session_state["ai_chat_history"]:

            st.divider()

            if st.button(
                "Clear Chat History",
                type="secondary"
            ):

                st.session_state["ai_chat_history"] = []

                st.rerun()
