import streamlit as st
import pandas as pd
from data_manager import DataManager
from ai_service import AIService

# Initialize Services
data_manager = DataManager()
ai_service = AIService()

# Page Config
st.set_page_config(page_title="Smart SOW Tool", layout="wide")

# Sidebar - Role Selection
st.sidebar.title("Smart SOW Tool")
st.sidebar.markdown("---")
role = st.sidebar.selectbox(
    "Select Role",
    ["Hiring Manager", "Supplier", "Approver", "Procurement", "Admin"]
)

st.sidebar.info(f"Logged in as: **{role}**")

def render_admin_view():
    st.title("Admin Configuration")

    tab1, tab2 = st.tabs(["Templates", "Approval Limits"])

    with tab1:
        st.subheader("SOW Templates")
        templates = data_manager.load_templates()

        template_names = list(templates.keys())
        selected_template = st.selectbox("Select Template to Edit", template_names)

        if selected_template:
            t_data = templates[selected_template]
            new_desc = st.text_area("Description", t_data.get("description", ""))

            # Simple list editor for sections
            sections_str = "\n".join(t_data.get("sections", []))
            new_sections = st.text_area("Sections (one per line)", sections_str)

            if st.button("Save Template Changes"):
                t_data["description"] = new_desc
                t_data["sections"] = [s.strip() for s in new_sections.split("\n") if s.strip()]
                templates[selected_template] = t_data
                data_manager.save_templates(templates)
                st.success(f"Updated {selected_template}")

    with tab2:
        st.subheader("Approval Limits (Simulation)")
        st.info("In a real app, you would configure dollar thresholds here. For this demo, Approvers handle all SOWs > $0.")

def render_hiring_manager_view():
    st.title("Hiring Manager - SOW Creation")

    # Simple State Management for Wizard
    if 'hm_sow_data' not in st.session_state:
        st.session_state.hm_sow_data = {}

    templates = data_manager.load_templates()

    # 1. Template Selection
    st.subheader("1. Project Setup")
    col1, col2 = st.columns(2)
    with col1:
        template_name = st.selectbox("Select Engagement Type", list(templates.keys()))
        st.session_state.hm_sow_data['template_type'] = template_name
    with col2:
        project_title = st.text_input("Project Title")
        st.session_state.hm_sow_data['title'] = project_title

    # 2. Content Generation
    st.subheader("2. Define Content")

    template_data = templates[template_name]
    sections = template_data.get("sections", [])

    # Store section content in session state
    if 'section_content' not in st.session_state:
        st.session_state.section_content = {s: "" for s in sections}

    for section in sections:
        with st.expander(f"Section: {section}", expanded=True):
            col_a, col_b = st.columns([1, 1])

            with col_a:
                st.markdown("#### Draft Points")
                points = st.text_area(f"Key points for {section}", key=f"points_{section}", height=150)
                if st.button(f"Generate {section} with AI", key=f"btn_gen_{section}"):
                    generated = ai_service.generate_content(section, points)
                    st.session_state.section_content[section] = generated

            with col_b:
                st.markdown("#### Final Content")
                final_text = st.text_area("Edit Generated Content", value=st.session_state.section_content.get(section, ""), key=f"final_{section}", height=150)
                st.session_state.section_content[section] = final_text

                # Compliance Check
                if final_text:
                    report = ai_service.validate_compliance(final_text)
                    if report["compliant"]:
                        st.success("AI Compliance Check: Passed")
                    else:
                        st.error("AI Compliance Check: Issues Found")
                        st.write(f"**Risks:** {', '.join(report['issues'])}")
                        st.info(f"**Suggestion:** {report['suggestion']}")

    # 3. Actions
    st.markdown("---")
    st.subheader("3. Review & Submit")

    # Assemble the full SOW object
    current_sow = {
        "title": st.session_state.hm_sow_data.get('title', 'Untitled'),
        "template": st.session_state.hm_sow_data.get('template_type'),
        "content": st.session_state.section_content,
        "author": "Hiring Manager" # Simulation
    }

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Save as Draft"):
            current_sow['status'] = 'Draft'
            data_manager.save_sow(current_sow)
            st.success("Saved as Draft!")

    with c2:
        if st.button("Submit to Supplier"):
            if not current_sow['title']:
                st.error("Please provide a Project Title.")
            else:
                current_sow['status'] = 'Pending Supplier'
                data_manager.save_sow(current_sow)
                st.success("Submitted to Supplier!")
                # Reset state
                st.session_state.hm_sow_data = {}
                st.session_state.section_content = {s: "" for s in sections}
                st.rerun()

def render_supplier_view():
    st.title("Supplier Portal")
    st.markdown("Review SOWs sent by Hiring Managers.")

    sows = data_manager.load_sows()
    pending_sows = [s for s in sows if s.get('status') == 'Pending Supplier']

    if not pending_sows:
        st.info("No SOWs pending your review.")
        return

    for sow in pending_sows:
        with st.expander(f"{sow.get('title')} ({sow.get('template')})", expanded=True):
            st.write(f"**ID:** {sow.get('id')}")
            st.write(f"**Created:** {sow.get('created_at')}")

            # Show content
            for section, content in sow.get('content', {}).items():
                st.markdown(f"**{section}**")
                st.write(content)
                st.markdown("---")

            c1, c2 = st.columns(2)
            with c1:
                if st.button("Accept & Sign", key=f"accept_{sow['id']}"):
                    data_manager.update_sow_status(sow['id'], 'Pending Approval', "Supplier Accepted")
                    st.success("SOW Accepted! Sent for Internal Approval.")
                    st.rerun()
            with c2:
                if st.button("Request Changes", key=f"reject_{sow['id']}"):
                    data_manager.update_sow_status(sow['id'], 'Draft', "Supplier Requested Changes")
                    st.warning("Returned to Hiring Manager for revision.")
                    st.rerun()

def render_approver_view():
    st.title("Approver Dashboard")
    st.markdown("Approve SOWs based on authority limits.")

    sows = data_manager.load_sows()
    pending_approval = [s for s in sows if s.get('status') == 'Pending Approval']

    if not pending_approval:
        st.info("No SOWs requiring approval.")
        return

    for sow in pending_approval:
        with st.expander(f"{sow.get('title')} - Waiting for Approval", expanded=True):
            st.write(f"**Template:** {sow.get('template')}")
            st.write("Full content available for review...")

            if st.button("Approve SOW", key=f"approve_{sow['id']}"):
                data_manager.update_sow_status(sow['id'], 'Active', "Approved by Management")
                st.success("SOW Approved and Active!")
                st.rerun()

def render_procurement_view():
    st.title("Procurement Oversight")
    st.markdown("Global view of all SOW transactions.")

    sows = data_manager.load_sows()
    if not sows:
        st.info("No records found.")
        return

    df = pd.DataFrame(sows)
    # Simplify view
    display_cols = ['id', 'title', 'template', 'status', 'created_at', 'updated_at']
    # Handle missing cols gracefully
    existing_cols = [c for c in display_cols if c in df.columns]

    st.dataframe(df[existing_cols], use_container_width=True)

    st.subheader("Metrics")
    st.bar_chart(df['status'].value_counts())

# Main Routing
if role == "Admin":
    render_admin_view()
elif role == "Hiring Manager":
    render_hiring_manager_view()
elif role == "Supplier":
    render_supplier_view()
elif role == "Approver":
    render_approver_view()
elif role == "Procurement":
    render_procurement_view()
