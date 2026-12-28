# Knowledge

The most valuable resource. Or maybe it was time? Or data?

This directory contains the data and tools used to maintain my personal knowledge graph.

The goal is to build a structured, interconnected representation of information about my
interests, activities, professional experience and personal life, using RDF and existing
vocabularies whenever possible.

## Structure

```bash
knowledge/
├── README.md
├── data/
│   ├── README.md
│   ├── sources/
│   ├── graphs/
│   ├── shapes/
│   └── queries/
└── scripts/
    ├── knowledge.py
    ├── books.py
    ├── movies.py
    ├── plays.py
    ├── cv.py
    ├── hardware.py
    ├── software.py
    └── common/
        └── __init__.py
```

## Data

Data is maintained in Git and stored primarily as Turtle (TTL).

The `data/sources` directory contains original data downloaded from external services
or maintained manually.

The `data/graphs` directory contains the canonical RDF representations. Each graph is
loaded into a named graph within a shared Apache Jena dataset.

Named graphs allow different domains of information to be maintained independently while
remaining queryable together using SPARQL.

See [`data/README.md`](./data/README.md) for more information.

## Management

The `scripts` directory contains tools for managing the knowledge graph.

These include:

- Starting and managing Apache Jena Fuseki.
- Importing and updating data from external services.
- Converting source data into RDF.
- Validating RDF data using SHACL.
- Executing SPARQL queries.
- Generating content for the Hugo static website.

The general arguments supported in each management script are:

- `--fetch` Fetch data from external services.
- `--validate` Validate RDF data using SHACL.
- `--query` Execute SPARQL queries.
- `--generate` Generate content for the Hugo static website.
- `--help` Display help information.

A CLI façade is provided to simplify the management of the knowledge graph.
The same way that `scripts/movies.py --fetch` can be called, the `knowledge movies --fetch`
command can be used to fetch data about books.

## Workflow

```mermaid
flowchart TD
    subgraph Sources["Data sources"]
        A["External services"]
        B["Manually maintained data"]
        C["Personal records"]
    end

    subgraph Pipeline["Knowledge pipeline"]
        D["Import / Update scripts"]
        E["Source data"]
        F["RDF generation"]
        G["Generated RDF"]
        H["SHACL validation"]
    end

    subgraph Storage["Version-controlled data"]
        I[("Git repository")]
        J["Canonical Turtle graphs"]
    end

    subgraph Runtime["Knowledge store"]
        K[("Apache Jena / Fuseki")]
        L["Named graphs"]
    end

    subgraph Consumers["Consumers"]
        M["SPARQL queries"]
        N["Hugo static site"]
        O["CV generation"]
        P["Data analysis"]
        Q["AI / MCP integrations"]
    end

    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|Valid| J
    H -->|Invalid| R["Report validation errors"]
    J --> I
    I --> K
    K --> L
    L --> M
    M --> N
    M --> O
    M --> P
    M --> Q
```
