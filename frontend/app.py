import streamlit as st
import requests
import base64

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="AI Research Assistant", layout="wide")
st.title("AI Research Assistant")

query = st.text_input("Enter research topic or query", "")
num = st.slider("Number of search results to fetch", 1, 10, 5)

if st.button("Run research"):
    if not query.strip():
        st.error("Please enter a query.")
    else:
        with st.spinner("Running research pipeline..."):
            try:
                resp = requests.post(f"{BACKEND_URL}/research", json={"query": query, "num_results": num}, timeout=120)
                resp.raise_for_status()
                data = resp.json()
            except requests.exceptions.HTTPError as e:
                st.error(f"Backend error (500): {resp.text}")
                st.stop()
            except Exception as e:
                st.error(f"Request failed: {e}")
                st.stop()
        
        # Display consolidated summary
        st.subheader("📊 Research Summary")
        st.write(data.get("consolidated", "No summary available."))
        
        # Display key points/bullets
        st.subheader("🔑 Key Points")
        bullets = data.get("bullets", [])
        if bullets:
            for bullet in bullets:
                st.markdown(f"• {bullet}")
        else:
            st.info("No key points available.")
        
        # Display per-source summaries
        st.subheader("📄 Per-Source Summaries")
        per_source = data.get("per_source", [])
        if per_source:
            for source in per_source:
                st.markdown(f"**{source.get('title') or source.get('url')}**")
                st.write(source.get('summary', 'No summary.'))
                st.caption(f"[Link]({source.get('url')})")
                st.divider()
        else:
            st.info("No per-source summaries available.")
        
        # Display references
        st.subheader("🔗 References")
        references = data.get("references", [])
        if references:
            for ref in references:
                st.markdown(f"- [{ref.get('title') or ref.get('url')}]({ref.get('url')})")
        else:
            st.info("No references available.")
        
        # Download PDF button
        st.subheader("📥 Download PDF Report")
        pdf_b64 = data.get("pdf_b64")
        if pdf_b64:
            pdf_bytes = base64.b64decode(pdf_b64)
            st.download_button(
                "⬇️ Download Research PDF", 
                data=pdf_bytes, 
                file_name=f"research_{query[:30].replace(' ', '_')}.pdf", 
                mime="application/pdf"
            )