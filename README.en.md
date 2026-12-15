# Product Experience 101

[Português](README.md) · [Skill instructions](skills/product-experience-101/SKILL.md) · [MIT license](LICENSE)

An agent skill for auditing, prototyping and redesigning web, mobile and desktop applications. Start with a task someone needs to finish, follow it across screens and check what happens when it fails.

Imagine filtering a catalog, inspecting a result and going back. The app drops the filters and jumps to the first item. This skill asks the agent to inspect that transition, preserve the right state, compare alternative layouts and verify the return path with both touch and keyboard.

## Install

In your target project, run the following command with Git and a compatible Node.js version. Choose the agents and installation scope in the [skills CLI](https://github.com/vercel-labs/skills).

~~~sh
npx skills add luizfpb/product-experience-101 --skill product-experience-101
~~~

Alternatively, copy the full [skill folder](skills/product-experience-101) into `.claude/skills/` for Claude Code or `.agents/skills/` for Codex and Antigravity. Keep a backup before replacing an existing copy. The instructions and reference material are written in Portuguese. Ask your agent to work in your preferred language.

## Try it

> Use product-experience-101 to audit the search and detail views. Check what happens when I return to a filtered list or the selected item disappears. Distinguish observed problems from assumptions. Give me reproducible tests and leave the code unchanged.

> Prototype two ways to edit a long draft on a phone. Use identical synthetic content. Demonstrate error recovery and explain how to decide between the alternatives before implementation.

## Scope

- Trace navigation, forms, state transitions, permissions and recovery paths.
- Design around the platform, user intent and consequences of mistakes.
- Review typography, visual hierarchy, language and the role of decorative elements.
- Inspect number formatting, units, gaps, changing definitions and chart selection.
- Check focus, keyboard access, touch, zoom and reduced motion.
- Separate mockups, implemented changes, blocked screens and verified results.
- For whole-app requests, reconcile the screen list against an independent discovery source and record a decision for every screen, including the ones kept as they are.
- Assign colour by role so a brand accent does not end up on everything.
- Design each device category on its own terms (phone, tablet, desktop, large monitors) and look for space that does no work: content locked in a narrow central strip, near-empty cards, a tablet treated as a stretched phone, a column or action that disappears at one size.
- Explore alternatives in proportion to real creative uncertainty, with no fixed number of options, and question the house style the skill itself would repeat.
- Judge the rendered result in use, including states reached after clicks and form errors, then fix the cause and look again.
- Work directly: the process is proportional to the request, with no intermediate documents or approval requests for local, reversible decisions.

The optional Python 3.10+ tools use only the standard library. Run `python -m unittest discover -s tests -v` from the repository root. They locate source patterns worth inspecting, list candidate screens from code, reconcile discoveries with inventory and evidence, compare screenshots by pixels and, when a Chromium browser is already installed, inspect rendered local pages. None certifies accessibility, authorship or design quality. A working application or preview is needed to verify rendered interactions.

Copyright (c) 2026 [@luizfpb](https://github.com/luizfpb). [MIT](LICENSE).
