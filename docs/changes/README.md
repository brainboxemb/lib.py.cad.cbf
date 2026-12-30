# Changes

One file for every mistake and every new function, written before the code. The number is that of the issue:
`57-radius-of-a-fixed-corner.md`. [When you need one, and who agrees](../../CONTRIBUTING.md#agree-before-you-build).

A file says what and why. What was built and tested is in the pull request. Keep it short, and leave out a part that
really says nothing. After the merge the file stays as it was agreed; how CBF works now is in the other documents.

## A mistake

| Part | What it says |
| --- | --- |
| Kind | a mistake or a limit, in which program, and whether you get a message |
| Smallest example | the shortest model that goes wrong |
| Expected and measured | the volumes: by hand, in SolidCraft and in MitCAD |
| Where it is, and why | the file and the function, and the cause |
| What CBPF does | the same model there, when it can be written |
| Which test missed it | and which one should have found it |
| Solution | what changes, and what that means for other code and existing models |
| Ready when | what must be measured or tested |

## A new function

| Part | What it says |
| --- | --- |
| What it is for | the model that needs it |
| How you write it | an example, and what is not part of it |
| What the programs do | in SolidCraft and in MitCAD, with a probe when we are not sure |
| Different from CBPF | and why |
| What it means for existing models | also when that is nothing |
| Tests | the rules and scenarios, with values calculated by hand |
| Ready when | what must be measured or tested |

A change of the architecture or of how we work uses the second list, without the parts that do not fit.
