app_name = "coresa_deps"
app_title = "CORESA Deps"
app_publisher = "CORESA"
app_description = "Python dependency shim for the CORESA CRM bench (provides audioop-lts for pydub on Python 3.13)."
app_email = "1diego1rq@gmail.com"
app_license = "mit"

# This app intentionally ships no DocTypes, hooks, or UI. Its only job is to carry
# Python package dependencies (see pyproject.toml) into the bench virtualenv so that
# other installed apps (clefincode_chat) can import them.
