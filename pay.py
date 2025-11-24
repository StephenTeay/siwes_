import streamlit as st
import pandas as pd
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="SIWES Payment Tracker Dashboard",
    page_icon="💰",
    layout="wide"
)

# Initialize or load data
@st.cache_data
def load_data():
    if os.path.exists('response.csv'):
        df = pd.read_csv('response.csv')
        df['matric'] = df['matric'].astype('string').str[-6:]
        return df
    else:
        # Create empty dataframe with required columns
        return pd.DataFrame(columns=['matric', 'status', 'mode'])

def save_data(df):
    df.to_csv('response.csv', index=False)
    st.cache_data.clear()

# Load data
df = load_data()

# Title
st.title("💰 Payment Tracker Dashboard")
st.markdown("---")

# Statistics Section
col1, col2, col3, col4, col5 = st.columns(5)

total_students = len(df)
paid_students = len(df[df['status'] == 'paid'])
unpaid_students = total_students - paid_students
cash_payments = len(df[df['mode'] == 'cash'])
online_payments = len(df[df['mode'] == 'online'])

with col1:
    st.metric("Total Students", total_students)

with col2:
    st.metric("Paid", paid_students, delta=f"{(paid_students/total_students*100) if total_students > 0 else 0:.1f}%")

with col3:
    st.metric("Unpaid", unpaid_students)

with col4:
    st.metric("Cash Payments", cash_payments)

with col5:
    st.metric("Online Payments", online_payments)

st.markdown("---")

# Two column layout for input and table
col_left, col_right = st.columns([1, 2])

with col_left:
    st.subheader("📝 Update Payment Status")
    
    # Input form
    with st.form("payment_form"):
        matric_input = st.text_input("Enter Matric Number", max_chars=20)
        mode_input = st.selectbox("Payment Mode", ["cash", "online"])
        submit_button = st.form_submit_button("Update Payment")
        
        if submit_button:
            if matric_input.strip():
                matric_key = matric_input.strip()[-6:]
                
                # Check if matric exists
                mask = df['matric'] == matric_key
                
                if mask.any():
                    # Update existing record
                    df.loc[mask, 'status'] = 'paid'
                    df.loc[mask, 'mode'] = mode_input
                    save_data(df)
                    st.success(f"✅ Payment status for {matric_key} updated to 'paid' via {mode_input}")
                    st.rerun()
                else:
                    # Add new record
                    new_row = pd.DataFrame({
                        'matric': [matric_key],
                        'status': ['paid'],
                        'mode': [mode_input]
                    })
                    df = pd.concat([df, new_row], ignore_index=True)
                    save_data(df)
                    st.success(f"✅ {matric_key} added and marked as paid via {mode_input}")
                    st.rerun()
            else:
                st.error("❌ Please enter a matric number")
    
    st.markdown("---")
    
    # File upload section
    st.subheader("📤 Upload CSV")
    uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])
    
    if uploaded_file is not None:
        try:
            new_df = pd.read_csv(uploaded_file)
            
            # Validate columns
            if 'matric' not in new_df.columns or 'status' not in new_df.columns or 'mode' not in new_df.columns:
                st.error("❌ CSV must have 'matric', 'status', and 'mode' columns")
            else:
                new_df['matric'] = new_df['matric'].astype('string').str[-6:]
                save_data(new_df)
                st.success("✅ CSV uploaded successfully!")
                st.rerun()
        except Exception as e:
            st.error(f"❌ Error reading CSV: {str(e)}")
    
    # Download button
    if not df.empty:
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Current Data",
            data=csv,
            file_name=f'response_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            mime='text/csv',
        )

with col_right:
    st.subheader("📊 Payment Records")
    
    # Search/Filter
    search_query = st.text_input("🔍 Search by Matric Number", "")
    
    # Filter options
    filter_option = st.radio("Filter by Status", ["All", "Paid", "Unpaid"], horizontal=True)
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_query:
        filtered_df = filtered_df[filtered_df['matric'].str.contains(search_query, na=False)]
    
    if filter_option == "Paid":
        filtered_df = filtered_df[filtered_df['status'] == 'paid']
    elif filter_option == "Unpaid":
        filtered_df = filtered_df[filtered_df['status'] != 'paid']
    
    # Display dataframe
    if not filtered_df.empty:
        # Style the dataframe
        def highlight_status(row):
            if row['status'] == 'paid':
                return ['background-color: #d4edda']*len(row)
            else:
                return ['background-color: #f8d7da']*len(row)
        
        styled_df = filtered_df.style.apply(highlight_status, axis=1)
        st.dataframe(styled_df, use_container_width=True, height=400)
        
        st.caption(f"Showing {len(filtered_df)} of {len(df)} records")
    else:
        st.info("No records found")

# Footer
st.markdown("---")
