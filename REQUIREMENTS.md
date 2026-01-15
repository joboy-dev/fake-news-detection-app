## Requirements

This document outlines the functional and non-functional requirements for the Fake News Detector application built with Streamlit, SQLAlchemy, and a scikit-learn model.

### Functional Requirements

- The user should be able to register with name, email, password, and confirm password.
- The user should be able to receive immediate feedback if the provided email is invalid.
- The user should be able to receive immediate feedback if the password and confirm password do not match.
- The user should be able to see an error if the email is already registered.
- The user should be able to have their password stored securely using `bcrypt_sha256` hashing.
- The user should be able to log in using registered email and password.
- The user should be able to persist authentication status within the app session after successful login.
- The user should be able to be redirected to the login page when accessing protected pages without authentication.
- The user should be able to log out and clear the current session.
- The user should be able to enter a single text and get a prediction of Fake or Real.
- The user should be able to have single detection results saved to the database with text, label string, label id, and timestamp.
- The user should be able to paste multiple lines of text and run batch fake-news detection.
- The user should be able to upload a `.txt` or `.pdf` file for batch detection and view the extracted text before processing.
- The user should be able to start a batch detection job without blocking the UI.
- The user should be able to view an overview dashboard with charts summarizing Fake vs Real detections.
- The user should be able to view historical batch analyses, including visual charts and detailed tables.
- The user should be able to view a tabular history of their detection results.
- The user should be able to access a profile page (read-only details; extendable for edits).
- The user should be able to navigate between `Auth`, `Detection`, `Dashboard`, `Profile`, and `Logout` pages depending on authentication state.
- The user should be able to have predictions made using a pre-trained model.
- The user should be able to have input text normalized using the same preprocessing as training (lowercasing, URL/emoji removal, punctuation stripping, etc.).
- The user should be able to have detections and batch detections stored in the database via SQLAlchemy models.

### Non-Functional Requirements

- **Security**: Passwords must be hashed using `bcrypt_sha256`; plaintext passwords must never be stored.
- **Authentication Protection**: Protected pages must be inaccessible without a valid session and should redirect unauthenticated users to authentication.
- **Data Privacy**: User data, including detection texts, must be stored securely and used only for the app’s purposes.
- **Performance**: Batch detection must run in a background thread to keep the UI responsive.
- **Reliability**: Model files and vectorizers must be present under `models/`; absence should be surfaced with clear errors.
- **Robust Data Loading**: Training must tolerate malformed CSV rows, handle semicolon separators, and drop rows missing required fields.
- **Consistency**: Text preprocessing at inference must mirror training preprocessing to ensure prediction validity.
- **Usability**: The UI must provide clear feedback on success, errors, and processing states (e.g., batch started).
- **Observability**: The system should provide logs for debugging and operational visibility (via utilities in `utils/`).
- **Portability**: The application must run on Python 3.12 with dependencies specified in `requirements.txt`.
- **Maintainability**: Code must use clear service and model abstractions (`services/`, `db/models/`) to simplify updates.
- **Compatibility**: The application must use dependency versions compatible with the selected Python version and libraries (e.g., pinned `bcrypt`).
- **Scalability (Data Volume)**: The system should handle reasonably large batch inputs without blocking the UI, within Streamlit constraints.
- **Availability**: Core features (login, detection, history) should remain available despite occasional malformed input data.
- **Accessibility**: The UI should use straightforward forms, tabs, and charts to be easily navigable by non-technical users.

### Domain Objects and Storage

- **User**: Stores user credentials and profile details.
- **FakeNewsDetectionRecord**: Stores single detection results (`text`, `label_str`, `label`, `user_id`, timestamps).
- **BatchFakeNewsDetection**: Stores aggregated batch results as JSON with `user_id` and timestamps.

### External Interfaces

- **Streamlit UI**: Provides the web interface for auth, detection, dashboard, and profile.
- **SQLAlchemy ORM**: Manages database interactions and migrations (via Alembic scaffolding).
- **Scikit-learn/Joblib**: Loads the trained classifier and vectorizer for inference.
- **File Upload**: Accepts `.txt` and `.pdf` for batch processing; extracts text from PDFs using `PyPDF2`.

### Operational Requirements

- **Environment**: Python 3.12, dependencies from `requirements.txt`.
- **Artifacts**: Model and vectorizer files must exist in `models/` prior to running detection pages.
- **Database**: A configured SQL database must be available; tables are created via SQLAlchemy models and migrations.


