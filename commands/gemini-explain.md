Use Gemini to explain a codebase or folder to someone new. Great for onboarding.

## Instructions

1. Parse the target from $ARGUMENTS. Expect a folder path.
   If no arguments, ask: "Which project folder should Gemini explain?"

2. Call `gemini_prompt` with:
   - `model`: `pro`
   - `thinking_level`: `medium`
   - `working_directory`: The target folder
   - `prompt`:
     ```
     You are onboarding a new developer to this codebase. Read all files and explain:

     ## What This Project Does
     (2-3 sentences)

     ## Tech Stack
     | Layer | Technology |
     (identify from package.json, requirements.txt, Cargo.toml, go.mod, etc.)

     ## Project Structure
     (tree-style layout of key folders/files with one-line purpose each)

     ## How It Works
     (trace the main flow: entry point → key modules → output)

     ## Key Files to Read First
     (top 5 files a new developer should start with, and why)

     ## Gotchas
     (anything non-obvious: env vars needed, build quirks, naming oddities)
     ```

3. Present Gemini's explanation to the user.

## Examples

```
/gemini-explain ~/my-project
/gemini-explain ~/Desktop/open-source-repo
```

<!-- github.com/ankitdotgg/making-gemini-useful-with-claude -->
