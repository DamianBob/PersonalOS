# Code Review Sub-Agent

## Goal
Provide an independent, comprehensive review of execution scripts with fresh eyes. Analyze code for efficiency, effectiveness, security, and adherence to best practices. Deliver actionable recommendations to improve code quality.

## Inputs
- **Script Path**: Path to the execution script to review (e.g., `execution/scrape_apify.py`)
- **Context** (Optional): Description of what the script should do, any known issues, or specific areas of concern

## Tools/Scripts
- **Method**: Claude Code Skill (forked context sub-agent)
- **Skill Location**: `.claude/skills/reviewer-subagent/SKILL.md`
- **Model**: Claude Opus 4.5 (configured in skill YAML)
- **Token Source**: Uses Claude Code's token budget (no external API key needed)
- The reviewer operates with **ZERO context inheritance**:
  - Spawned as fresh Task agent with no conversation history
  - Must read files directly from disk using Read tool
  - Cannot access parent agent's accumulated context
  - Completely objective perspective
- **This ensures true objectivity** - the reviewer cannot be influenced by the main agent's biases or assumptions

## Process

1. **Automatic Invocation by Orchestrator**

   The orchestrator **automatically** spawns a reviewer Task agent:
   - After creating a new script in `execution/`
   - After modifying an existing script (>10 lines changed)
   - Before deploying webhooks or production tools
   - After fixing a bug (post-fix verification)

   **How it works:**
   ```
   Orchestrator invokes: Skill(skill="reviewer-subagent", args="script_path=...")
        ↓
   Claude Code spawns forked context sub-agent (ZERO context inheritance)
        ↓
   Sub-agent reads: directives/review_execution_script.md (this file)
        ↓
   Sub-agent reads target script from disk
        ↓
   Sub-agent performs comprehensive analysis per directive
        ↓
   Returns structured review (Critical/High/Medium/Low issues)
        ↓
   Orchestrator applies Critical/High priority fixes
   ```

   **The reviewer NEVER sees:**
   - Orchestrator's conversation history
   - What the user said
   - What errors occurred previously
   - Any accumulated context

   **The reviewer ONLY sees:**
   - The prompt from `reviewer_prompt.md`
   - The script file (via Read tool)
   - Fresh, objective analysis

2. **Review Output**
   - The reviewer analyzes the script across multiple dimensions:
     - **Efficiency**: Performance optimizations, unnecessary operations, better algorithms
     - **Effectiveness**: Does it solve the problem correctly? Edge cases handled?
     - **Security**: API key handling, input validation, injection vulnerabilities
     - **Code Quality**: Readability, maintainability, error handling
     - **Best Practices**: Pythonic patterns, modern standards, dependency management
     - **Architecture**: Separation of concerns, reusability, testability

3. **Apply Recommendations**
   - The reviewer provides:
     - **Critical Issues**: Must-fix problems (security, correctness)
     - **High Priority**: Significant improvements (performance, reliability)
     - **Medium Priority**: Code quality enhancements
     - **Low Priority**: Nice-to-haves (style, minor optimizations)
   - You (orchestration layer) decide which recommendations to implement
   - Update the script based on approved recommendations

4. **Update Directive** (if applicable)
   - If the review reveals systemic issues or better patterns, update the corresponding directive
   - Document new best practices discovered through the review

## Outputs
**Primary Output**: Structured review report with:
- Executive summary
- Issues categorized by priority (Critical, High, Medium, Low)
- Specific code snippets with before/after suggestions
- Architectural recommendations
- Security findings
- Performance analysis

**Secondary Output**: Updated execution script (if changes are applied)

## Edge Cases
- **Script doesn't exist**: Reviewer will error, verify the path first
- **Script is too large**: Reviewer may need to break analysis into sections
- **Conflicting recommendations**: Use judgment or ask user for preference
- **Review disagrees with existing patterns**: Consider if the pattern should be updated system-wide

## Operating Principles

### When to Use the Reviewer
- **New scripts**: Review before first production use
- **After major changes**: Review updated scripts to ensure quality
- **Performance issues**: Use reviewer to identify bottlenecks
- **Before deployment**: Review webhook handlers and critical paths
- **Learning opportunity**: Review to understand better patterns

### When NOT to Use the Reviewer
- **Trivial changes**: One-line fixes, typo corrections
- **Experimental/prototype code**: Wait until it's closer to production
- **During active debugging**: Let the fix complete first

### Integration with Self-Annealing
The reviewer enhances the self-annealing loop:
1. Build script (or encounter error)
2. **Run reviewer** to get fresh perspective
3. Apply recommendations
4. Test the improved script
5. Update directive with learnings

This catches issues before they manifest as runtime errors and improves code quality proactively.

## Example Workflow

**User to Agent:**
"I just created `execution/new_scraper.py`. Review it before we test."

**Agent response:**
"I'll invoke the review sub-agent to analyze the script with fresh eyes."
[Agent automatically spawns reviewer Task agent]

**Reviewer Task agent:**
1. Reads `execution/new_scraper.py` from disk
2. Performs comprehensive analysis
3. Writes review to `.tmp/review_new_scraper_[timestamp].md`
4. Returns structured findings to orchestrator

**Reviewer identifies:**
- Critical: API key exposed in error messages
- High: Missing retry logic for failed requests
- Medium: Could use connection pooling for better performance
- Low: Variable naming could be more descriptive

**Review saved to:** `.tmp/review_new_scraper_[timestamp].md` (for reference)

**Agent then:**
1. Applies Critical and High priority fixes
2. Updates the script
3. Re-tests
4. Invokes documenter Task agent to capture learnings

## Notes
- The reviewer is a **Claude Code Skill** with forked context at `.claude/skills/reviewer-subagent/SKILL.md`
- Uses Claude Code's token budget (no external API needed)
- Has ZERO context inheritance - completely objective analysis
- The skill references this directive for complete review instructions
- Reviews are structured but insights vary based on code complexity
- The reviewer only sees the code itself (no runtime state)
- For runtime issues, combine reviewer insights with error logs and stack traces
- **Saves review to `.tmp/review_[script]_[timestamp].md` AND returns to orchestrator**
