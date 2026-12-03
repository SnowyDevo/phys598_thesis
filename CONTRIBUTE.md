# Contributing Guidelines

TO ALL CONTRIBUTORS.
Please follow these guidelines so we can keep everything consistent and not run into problems.

## How to Contribute

### Author: Carl Aquino

1.  **ISSUES**
    - PLEASE before you push, place an issue that you need to work on
      - With that said, please also remember to look at [Issues](https://csgit.ucalgary.ca/seth.wuirch/cpsc219_project/-/issues) tab.
    - If you want to work on something else, comment and assign yourself.
    - If you found a bug in the code, please don't keep it a secret, use the groupchat or open the issue (do both ideally)
2.  **BRANCHING**
    - Create a branch from `main`, e.g.:

    ```bash
    git checkout -b feature/<description>
    ```

    - Use prefixes like:
      - `feature/` → new features
      - `fix/` → bug fixes
      - `docs/` → documentation changes
      - `test/` -> testing branch for experimentation
      - `general/` -> general changes (folder formatting, etc.)
      - e.g. a bugfix branch could be `git checkout -b fix/gravity-fix`.
    - You are allowed to branch off another branch, typically to experiment in a `test/` branch. Just document the branching

3.  **COMMITS**
    - Write clear commit messages. For example:

    ```
    fix: handle empty config files
    feature: added a save file with NBT
    docs: updated instructions
    ```

    - Format for CLI is `git commit -m "<commit-title>" -m "<commit-description>"`
    - If possible, add a description into the commit message too!

4.  **MERGE REQUESTS (MRs)**
    - Push your branch and open a Merge Request against `main`.
    - Link related issues in the MR desc (e.g. `closes #42`)
      - `#42` refers to the issue number in the GitLab project.
      - `closes` refers to the keyword, the issue will automatically close.
      - Other keywords include `fixes` and `resolves`.
    - Keep MRs focuses - small, reviewable chucks are better than one huge merges
    - Wait for at least one review, or talk with someone before merging. **PLEASE DO THIS!!**
      - Many times my Landlord modding team for Java MC just willy nilly merged and destroyed sections of main branch.
5.  **CODE STYLE**
    - camelCase please!
    - If possible, run a linter/formatter if possible
      - LINTERS:
      - `Checkstyle` for IntelliJ linting
      - `PMD` if you use anything else, for linting
      - `Spotbug` This is also useful, but only if available (Available in VSCode)
      - FORMATTERS:
      - `Google Java Format` Ideally just use this one. It's industry standard anyways.
    - Please only one public class per `.java` file

---

## Do's and Don'ts

- **DO:**
  - Open issues for discussion before merging any massive changes.
  - Use **Issues + MRs** for change requests.
  - Please make your comments clear
- **DON'T:**
  - Make a task file or make random files. Just put `// TODO:` in the code itself
  - NEVER push directly into `main`

---

### Notes for the Project

- Keep it **simple and readable**: Your groupmates might not be familiar with advanced tooling.
- Emphasize **branching, MRs, and issues**: This prevents merge conflicts and confusion (Merge conflicts will game end us fr)
- Use a **linter & formatter**: We want our code to be stylistically consistent to avoid confusion.
