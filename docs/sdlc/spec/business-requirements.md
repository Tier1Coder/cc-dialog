# Business Requirements

Business requirements state what cc-dialog must provide to its users. They do not prescribe how. Technical constraints are in `technical-requirements.md`; exclusions are in `out-of-scope.md`; verification is in `acceptance-criteria.md`.

| ID | Requirement |
|----|-------------|
| BR-1 | The user can hold a hands-free spoken conversation with Claude Code in the terminal, with strictly alternating turns: the user speaks, then Claude answers aloud, then the user speaks again. |
| BR-2 | Polish and English are supported at launch. Other languages are supported as far as the chosen speech models allow, and the supported set is documented. |
| BR-3 | Audio never leaves the user's machine. Only the recognised text reaches Claude. |
| BR-4 | The plugin runs on the reference laptop, or a weaker machine, without excessive load such as loud fans or a sluggish system. |
| BR-5 | When Claude starts working with tools, it says so and stops listening. After the work is finished it gives a short spoken report and listening resumes. |
| BR-6 | Installation takes one `/plugin install` command plus a one-time setup command. |
| BR-7 | The code is MIT-licensed. Models under other licences are downloaded, never bundled, and their licences are shown to the user. |
| BR-8 | Speech never approves a permission request. Approvals stay on the keyboard. |
| BR-9 | The user can leave the mode easily, either by a spoken phrase or by pressing Esc. |
