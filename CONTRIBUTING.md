# Contributing

Thank you for contributing to **Open Contribution**! 🚀

Open Contribution is a community-driven directory of open source projects.  
The goal is to help developers discover projects where they can learn, collaborate, and contribute.

Every contribution helps make open source more accessible.

---

## How to contribute

You can contribute by:

- Adding a new open source project
- Updating incorrect project information
- Improving documentation
- Reporting issues
- Suggesting improvements

---

## How to add a project

### 1. Fork this repository

Create your own copy of the repository on GitHub by clicking the **Fork** button.

### 2. Clone your fork

Clone the repository to your local machine:

```bash
git clone https://github.com/<your-username>/open-contribution.git
```
### 3. Create a new branch.

```bash
git checkout -b add-project-name
```

Example:

```bash
git checkout -b add-awesome-api
```

### 4. Run the interactive submission CLI

Install dependencies and run the automated project submission tool:

```bash
pip install -r requirements.txt
python add_project.py
```

The CLI will:
- Automatically validate your repository on GitHub.
- Evaluate repository health and generate a quality report.
- Guide you through entering tech stack, difficulty, and contribution types.
- Update `README.md` automatically, preserving formatting and alphabetical order.

### 5. Commit your changes.

Example:

```bash
git add README.md
git commit -m "docs: add project-name to directory"
```

### 7. Open a Pull Request.

Go to GitHub and create a Pull Request from your branch.

Explain briefly:

- What project was added.
- Why it should be included.
- Any relevant information.

---

## Submission Rules

The submitted project must:

- Be open source.
- Be publicly accessible.
- Have a clear README.
- Include an open source license.
- Welcome community contributions.
- Have an accessible repository.
- Provide enough information for contributors to understand the project.

---

## Project Format

All projects must follow this format:

| Project | Description | Tech Stack | Difficulty | Contribution | Good First Issues | Repository |
|---------|-------------|------------|------------|--------------|-------------------|------------|
| My Project | Awesome project | Next.js, Prisma | 🟢 Beginner | 💻 Code | ✅ | https://github.com/user/project |

---

## Difficulty Levels

Choose the appropriate difficulty level:

- 🟢 Beginner
  - Suitable for new contributors.
  - Requires basic knowledge.

- 🟡 Intermediate
  - Requires some experience.
  - May involve multiple concepts.

- 🔴 Advanced
  - Requires advanced technical skills.
  - Usually involves complex features or architecture.

---

## Contribution Types

Indicate what kind of contributions are welcome:

- 💻 Code
- 🎨 Design
- 📖 Documentation
- 🧪 Testing
- 🌍 Translation
- 📢 Community

---

## Good First Issues

Projects with beginner-friendly tasks should indicate it:

- ✅ Has beginner-friendly issues
- ❌ No beginner-friendly issues

A **Good First Issue** is a task specifically suitable for new contributors who want to make their first contribution.

---

## Pull Request Guidelines

Before submitting a Pull Request:

- Make sure the project information is accurate.
- Verify that the repository link works.
- Avoid duplicate projects.
- Follow the existing table format.
- Keep your changes focused.
- Write a clear commit message.

---

## Review Process

Each Pull Request will be reviewed by maintainers.

A Pull Request can be:

- ✅ Accepted
- 🔄 Requested for changes
- ❌ Rejected if it does not meet the requirements

---

## Code of Conduct

Please be respectful and constructive when interacting with other contributors.

Open Contribution is built by the community, for the community.

Thank you for helping improve the open source ecosystem! 🌍