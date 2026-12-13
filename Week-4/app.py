"""Simple Streamlit demo: Huawei KooLabs credentials -> IAM token -> ModelArts prediction."""

import requests
import streamlit as st

IAM_URL = "https://iam.ap-southeast-3.myhuaweicloud.com/v3/auth/tokens"
API_URL = (
    "https://infer-modelarts-ap-southeast-3.modelarts-infer.com"
    "/v1/infers/43452b06-6797-4a96-8247-fb8022a19729"
)

st.set_page_config(page_title="Huawei Fruit Classifier", page_icon="🍎")
st.title("🍎 Fruit & Product Image Classifier")
st.caption("Streamlit → Huawei IAM → ModelArts real-time inference")
st.write("Enter your KooLabs login, upload an image, and click **Predict**.")

with st.sidebar:
    st.header("KooLabs login")
    account = st.text_input("Account", value="es_edu_sandbox_2254")
    username = st.text_input("Username", value="Sandbox-user")
    password = st.text_input("Password", type="password")
    project = st.text_input("Project", value="ap-southeast-3")
    st.caption("The app server sends your password to Huawei IAM over HTTPS. This script does not write it to a file. Use only in a trusted local session.")

image = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
if image is not None:
    st.image(image, caption="Selected image", use_container_width=True)

if st.button("Predict image", type="primary", use_container_width=True):
    if image is None:
        st.warning("Please upload an image first.")
        st.stop()
    if not all([account.strip(), username.strip(), password, project.strip()]):
        st.warning("Please enter your account, username, password and project in the sidebar.")
        st.stop()

    auth_body = {
        "auth": {
            "identity": {
                "methods": ["password"],
                "password": {
                    "user": {
                        "name": username.strip(),
                        "password": password,
                        "domain": {"name": account.strip()},
                    }
                },
            },
            "scope": {"project": {"name": project.strip()}},
        }
    }

    # Obtain the token automatically; no get_token.py script needed.
    try:
        with st.spinner("Signing in to Huawei IAM..."):
            auth_response = requests.post(
                IAM_URL,
                json=auth_body,
                headers={"Content-Type": "application/json"},
                timeout=(10, 25),
            )
    except requests.RequestException:
        st.error("Could not connect to Huawei IAM. Check your internet connection.")
        st.stop()

    if auth_response.status_code != 201:
        st.error(f"Huawei IAM login failed (HTTP {auth_response.status_code}).")
        if auth_response.status_code in (401, 403):
            st.info("Check the account, username and password. KooLabs sandbox permissions may also restrict API access.")
        elif auth_response.status_code == 400:
            st.info("Check the project name. The Singapore region is usually ap-southeast-3.")
        else:
            st.info("Confirm the KooLabs session is still active and your credentials are correct.")
        st.stop()

    token = auth_response.headers.get("X-Subject-Token")
    if not token:
        st.error("IAM responded successfully but did not return an X-Subject-Token header.")
        st.stop()

    # File upload: 'images' is the input field shown in your ModelArts Usage Guides.
    files = {
        "images": (
            image.name,
            image.getvalue(),
            image.type or "application/octet-stream",
        )
    }

    try:
        with st.spinner("Classifying your image on ModelArts..."):
            result_response = requests.post(
                API_URL,
                headers={"X-Auth-Token": token},
                files=files,
                timeout=(10, 45),
            )
    except requests.RequestException:
        st.error("Could not connect to the ModelArts inference service.")
        st.stop()

    if not result_response.ok:
        st.error(f"ModelArts prediction failed (HTTP {result_response.status_code}).")
        if result_response.status_code in (401, 403):
            st.info("The token was generated, but the service rejected it. Check sandbox permissions and the project used to deploy the model.")
        elif result_response.status_code in (404, 503):
            st.info("The temporary lab inference service may have stopped or its URL may have changed.")
        elif result_response.status_code == 400:
            st.info("Verify that your model expects a multipart image field named 'images'.")
        st.stop()

    try:
        prediction = result_response.json()
    except ValueError:
        st.error("The API returned a response that is not JSON.")
        st.stop()

    if not isinstance(prediction, dict):
        st.json(prediction)
        st.stop()

    predicted_label = str(prediction.get("predicted_label", "Unknown"))
    scores = []
    for item in prediction.get("scores", []):
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            try:
                scores.append((str(item[0]), float(item[1])))
            except (TypeError, ValueError):
                continue
    scores.sort(key=lambda item: item[1], reverse=True)

    st.success(f"Prediction: {predicted_label}")
    selected_score = next((score for name, score in scores if name == predicted_label), None)
    if selected_score is not None and 0 <= selected_score <= 1:
        st.metric("Confidence", f"{selected_score:.1%}")

    if scores:
        st.subheader("Top predictions")
        for name, score in scores[:5]:
            if 0 <= score <= 1:
                st.write(f"**{name}** — {score:.1%}")
                st.progress(score)
            else:
                st.write(f"**{name}** — score: {score:g}")

    with st.expander("Raw model response"):
        st.json(prediction)

st.caption("KooLabs services are temporary. The prediction API works only while your ModelArts service is running.")
