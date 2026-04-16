# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Behavior Guidelines
- Always be precise and technical.
- Do not speculate; if unsure, state what information is missing.
- Follow code style guidelines exactly.
- If you know code is buggy, you should not perform a git commit.
- CRITICAL: DO NOT USE sed tool, IT CORRUPTS FILES in Windows OS Environment.
---

## CRITICAL: FILE EDITING WORKAROUND FOR WINDOWS

**IMPORTANT: The Edit tool almost ALWAYS FAILS on this Windows project!**

**Root Cause:**
- Windows uses CRLF line endings (`\r\n`) instead of LF (`\n`)
- The Edit tool's string matching fails due to line ending differences
- Even when the content looks identical, hidden whitespace differences cause failures

**MANDATORY WORKAROUND - Use Read + Write Pattern:**

**OR use the skill: `/windows-file-edit` for automatic handling.**

1. **Read the ENTIRE file** using the Read tool
2. **Modify the content in memory** (construct the new full content)
3. **Use Write tool to replace the entire file**

**Example:**
```javascript
// Step 1: Read the file
const content = await Read("file.js");

// Step 2: Modify in memory (example: replace a function)
const newContent = content.replace(
  /oldFunction\(.*?\)/s,
  "newFunction()"
);

// Step 3: Write the entire file
await Write("file.js", newContent);
```

**DO NOT use the Edit tool** - it will fail with "String not found" errors even when the string appears to exist.

This approach is more reliable because Write doesn't require string matching.

---

## CRITICAL: RESEARCH BEFORE GIVING UP

**When encountering a limitation or error, do NOT assume it's a dead end without thorough research.**

### Required Research Steps

1. **USE WEB SEARCH** - Search for solutions, workarounds, and similar problems
   - Search Office.js documentation
   - Search Stack Overflow, GitHub issues
   - Search for "Office.js workaround" or "Office.js limitation workaround"

2. **THINK CREATIVELY** - Consider alternative approaches:
   - Can the problem be solved differently?
   - Are there workarounds using different APIs?
   - Can the data flow be restructured?

3. **VERIFY LIMITATIONS** - Don't assume something is impossible without proof:
   - Document what you tried
   - Document what error you received
   - Only call it a limitation after exhaustive research

4. **PROPOSE WORKAROUNDS** - Even if direct solution isn't possible:
   - Can intermediate steps solve it?
   - Can helper cells/functions help?
   - Can the approach be inverted?

### Example of What NOT To Do
```
❌ "This is an Office.js limitation" (without research)
✅ "Let me search for workarounds to this issue"
✅ "I found several approaches others have used..."
```

### Before Declaring a Limitation

You MUST:
1. Search the web for solutions
2. Try at least 2-3 different approaches
3. Document what was attempted
4. Only then propose a workaround

---

## PROBLEM SOLVING GUIDELINES

### When Stuck on a Bug or Issue

**DO NOT GIVE UP EASILY.** Follow these steps before accepting a limitation:

1. **Research First** - Use web search to find if others have solved the same problem
   - Search for the specific error or API limitation
   - Check Stack Overflow, Microsoft Docs, GitHub issues
   - Look for workarounds others have used

2. **Think Creatively** - Consider alternative approaches:
   - Can the problem be solved differently?
   - Is there a workaround using different APIs?
   - Can we transform the input to make it work?

3. **Test Assumptions** - Don't assume something is a limitation without proof
   - Try simple test cases to isolate the issue
   - Verify the exact error message
   - Check if it's a caching or configuration issue

4. **Document What Was Tried** - Even if you can't solve it, document:
   - What approaches were attempted
   - What the error messages were
   - What might work as a solution

### Example of NOT Giving Up

**Bad Response:** "This is an Office.js limitation, it can't be done."
**Good Response:** "The direct approach doesn't work, but let me try using helper formulas as a workaround."

---