import streamlit as st
import pandas as pd
import numpy as np
import io

# ------------------ Page Config ------------------
st.set_page_config(
    page_title="Data Cleaning App",
    page_icon="🧹",
    layout="wide"
)

st.title("🧹 Data Cleaning App")
st.write("Upload a **CSV** or **Excel** file and clean your data step by step.")

# ------------------ File Upload ------------------
uploaded_file = st.file_uploader("Upload CSV or Excel File", type=["csv", "xlsx"])

if uploaded_file is not None:
    try:
        # Detect file type
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error("❌ Error reading file")
        st.exception(e)
        st.stop()

    st.success("✅ File uploaded successfully")

    # Reset cleaned_df for new uploads
    st.session_state.cleaned_df = df.copy()

    # ------------------ Data Preview ------------------
    st.subheader("👀 Original Data Preview")
    st.dataframe(st.session_state.cleaned_df.head(), use_container_width=True)

    # ------------------ Data Quality Summary ------------------
    st.subheader("📊 Data Quality Summary")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Missing Values", st.session_state.cleaned_df.isnull().sum().sum())
    with col2:
        st.metric("Duplicate Rows", st.session_state.cleaned_df.duplicated().sum())

    # ------------------ Data Cleaning Options ------------------
    st.subheader("🛠️ Data Cleaning Options")
    numeric_cols = st.session_state.cleaned_df.select_dtypes(include=np.number).columns.tolist()
    all_cols = st.session_state.cleaned_df.columns.tolist()

    col1, col2, col3 = st.columns([1, 1, 1])

    # -------- Remove Missing Values --------
    with col1:
        remove_na_cols = st.multiselect(
            "Columns to Remove Missing Values",
            options=all_cols,
            key="remove_na_cols"
        )
        if st.button("❌ Remove Rows with NaN", key="remove_na_btn"):
            if remove_na_cols:
                before = st.session_state.cleaned_df.shape[0]
                st.session_state.cleaned_df.dropna(subset=remove_na_cols, inplace=True)
                after = st.session_state.cleaned_df.shape[0]
                st.success(f"Removed {before - after} rows with missing values")
            else:
                st.warning("Select columns to remove missing values")

    # -------- Fill Missing Values --------
    with col2:
        fill_cols = st.multiselect(
            "Columns to Fill Missing Values",
            options=numeric_cols,
            key="fill_cols"
        )
        fill_method = st.selectbox("Fill Method", ["Mean", "Median", "Mode"], key="fill_method")
        if st.button("🔧 Fill Missing Values", key="fill_btn"):
            if not fill_cols:
                st.warning("Select numeric columns to fill missing values")
            else:
                for col in fill_cols:
                    if fill_method == "Mean":
                        st.session_state.cleaned_df[col].fillna(
                            st.session_state.cleaned_df[col].mean(), inplace=True
                        )
                    elif fill_method == "Median":
                        st.session_state.cleaned_df[col].fillna(
                            st.session_state.cleaned_df[col].median(), inplace=True
                        )
                    else:  # Mode
                        st.session_state.cleaned_df[col].fillna(
                            st.session_state.cleaned_df[col].mode()[0], inplace=True
                        )
                st.success(f"Missing values filled using {fill_method}")

    # -------- Remove Duplicate Rows --------
    with col3:
        dup_count = st.session_state.cleaned_df.duplicated().sum()
        st.metric("Current Duplicate Rows", dup_count)
        cols_for_dup = st.multiselect(
            "Columns to Check for Duplicates",
            options=all_cols,
            key="dup_cols"
        )
        if st.button("🧹 Remove Duplicate Rows", key="dup_btn"):
            before = st.session_state.cleaned_df.shape[0]
            if cols_for_dup:
                st.session_state.cleaned_df.drop_duplicates(subset=cols_for_dup, inplace=True)
            else:
                st.session_state.cleaned_df.drop_duplicates(inplace=True)
            after = st.session_state.cleaned_df.shape[0]
            st.success(f"Removed {before - after} duplicate rows")

    # Preview duplicate rows
    if dup_count > 0:
        if st.checkbox("👁️ Preview Duplicate Rows", key="preview_dup"):
            st.dataframe(
                st.session_state.cleaned_df[st.session_state.cleaned_df.duplicated(keep=False)],
                use_container_width=True
            )

    # ------------------ Side-by-Side Preview ------------------
    st.subheader("✨ Data Preview: Before vs After Cleaning")
    n_preview = st.slider("Select number of rows to preview", 5, 50, 10, step=5)
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Original Data**")
        st.dataframe(df.head(n_preview), use_container_width=True)
    with col2:
        st.write("**Cleaned Data**")
        st.dataframe(st.session_state.cleaned_df.head(n_preview), use_container_width=True)

    # ------------------ Download Cleaned File ------------------
    st.subheader("⬇️ Download Cleaned Data")
    buffer = io.BytesIO()
    st.session_state.cleaned_df.to_csv(buffer, index=False)
    buffer.seek(0)

    st.download_button(
        label="📥 Download Cleaned CSV",
        data=buffer,
        file_name="cleaned_data.csv",
        mime="text/csv"
    )

else:
    st.info("👆 Upload a CSV or Excel file to begin cleaning")

