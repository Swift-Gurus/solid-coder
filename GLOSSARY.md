# Workflow engine

Terms used when authoring workflows and presenting review work to the model.

## Language

**Assignment**

The workflows selected for a particular review target in the current batch. A target can be a file or a declaration.

_Avoid_ using this term for an individual **Step instance**.

**Step instance**

One occurrence of a workflow step for a particular input within a run. For example, classifying actions for one class is a step instance within that class's **Assignment**.
