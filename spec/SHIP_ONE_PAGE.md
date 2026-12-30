# Ship in one page

For any project that people use: a site, a service, an app, a tool on one computer.

**Test the final commit once, completely. Install that exact commit where nobody depends on it. Look at it. Put the same build where people use it.**

| Step | What | Stops when |
|---|---|---|
| 1. Build | The change and its tests in one commit; run only the tests written or touched. Search the tests for every list and count on a screen you change | one is red |
| 2. Test and install | One command: every test once, quick ones first, then the install on staging | any red: nothing is installed |
| 3. Look | Staging answers with the tested version; a person tries what changed | it does not, or the person says stop |
| 4. Go live | On the owner's go, which names the version: the same build, only its settings differ | the version that answers is not the one tested: put the old one back |

*Staging* is a second address for a site, a second port on a copy of the data for a tool on one computer, a test build for an app. Sign an app before step 2, so that the signed build is the one tested.

## Rules
1. Before every ship, one line: what does a user get? No line, no ship.
2. No check (a test, a step, a tool or a review) is added unless it names a defect that no existing one finds. One that cannot is removed. Once a month, ask it of the checks you already have.
3. After step 2 nothing is tested again.
4. A change that never reaches the people who use it is not a release. It travels with the next one.
5. A red is fixed, never shipped past. After three tries, stop and report. A failure while going live is an incident: put the old version back, and ask again before a new try.
6. Before going live, back up the data and prove the way back once, by restoring a copy.
7. New, empty tables ship like code. Changing or removing existing data needs its own go.

## While the owner is away
- It starts with the owner's words: which project, which version, until when. No end time, no start.
- Decided alone, with one line in the log each: anything that can be undone, up to staging.
- Always the owner's: going live, unless their words named the version; removals; messages to people; any change to existing data.
- A red stops the ship until the owner is back.
