# Repository presentation and setup

## Identity

- Display name: World Standards Engine
- Repository: andydrewie/world-standards-engine
- Primary branch: main

## GitHub About description

Use this short description:

> Building a business decision engine that connects standards, laws, and evidence across jurisdictions through XBRL, explicit rules, and Lean verification.

The full charter belongs in [CHARTER.md](../CHARTER.md). The README introduces the project and its current capabilities. Keep the website field empty until a real reviewable application is available.

Suggested topics: xbrl, lean4, formal-verification, decision-support, standards, regtech, sustainability, accounting, cybersecurity, supply-chain.

## Metadata update

At the time this foundation was prepared, the GitHub connector supported repository file writes but exposed no repository-description update operation. The available GitHub CLI was not authenticated, and the browser was signed out. The About description and topics therefore remain a separate setup step.

In an authenticated environment, use GitHub's repository settings or the supported GitHub CLI repository-edit command. Change only the description and agreed topics. Preserve visibility, branch protection, access, security, and existing unrelated metadata. Read the resulting metadata back to confirm success.

## Structure

The current repository contains a concise README, the charter, architecture, coverage status, agent instructions, this setup note, source-discovery notes, an implementation brief, and a populated domain catalog.

Implementation directories should appear when they contain real code, fixtures, or data. ARCHITECTURE.md defines their responsibilities. Avoid empty placeholder trees and duplicated rule engines.
