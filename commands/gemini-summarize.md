Use Gemini to summarize a file or folder of files. Gemini reads them in its 1M context — Claude never touches the content.

## Instructions

1. Parse the target from $ARGUMENTS. Expect a file path or folder path.
   If no arguments, ask: "What file or folder should Gemini summarize?"

2. Determine if it's a file or folder:
   - Single file: pass it in `files` parameter
   - Folder: set as `working_directory`, prompt Gemini to walk it

3. Call `gemini_prompt` with:
   - `model`: `flash`
   - `working_directory`: Parent folder of the target
   - `files`: [relative path] if single file
   - `prompt`:
     - For a single file:
       ```
       Read @<filename> and provide:
       1. One-paragraph summary
       2. Key points (5-7 bullets)
       3. Any action items or decisions mentioned
       ```
     - For a folder:
       ```
       Walk all files in this directory. Provide:
       1. What this project/folder contains (one paragraph)
       2. Key files and their purpose (markdown table: file | purpose)
       3. Notable patterns or concerns
       ```

4. Present Gemini's summary to the user.

## Examples

```
/gemini-summarize ~/Downloads/long-report.pdf
/gemini-summarize ~/Desktop/project-docs
/gemini-summarize ~/my-repo/src
```

<!-- github.com/ankitdotgg/making-gemini-useful-with-claude -->
