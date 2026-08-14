# SmartStore AI - AI Design Roadmap

## Current Status

This repository does not currently implement AI routes, AI answer generation, or AI workers.

The learning pipeline currently includes:

* sample global and store-specific Markdown knowledge files
* a LangChain `Document` loader with source and store-scope metadata
* recursive text chunking with overlap and source positions
* an offline command that previews chunks without calling an embedding or chat model

Gemini and pgvector dependencies are configured, but document embedding and vector indexing are not implemented yet.

## Why AI Still Fits The Product

The current backend already stores the kinds of operational data that future AI features would need:

* stores
* compartments and capacities
* products and product types
* inventory quantities
* purchase history
* billing history
* allocated vs unallocated stock

## Practical Future AI Use Cases

Potential future AI or rule-based features include:

* restock suggestions
* shelf placement suggestions
* compartment utilization analysis
* demand insights from billing history
* category and assortment suggestions

## Recommended Approach

The safest future design is:

```text
database stores facts
-> services aggregate operational data
-> rule-based checks produce signals
-> AI summarizes or prioritizes recommendations
```

## Suggested Phases

### Phase 1

Implement rule-based operational suggestions such as:

* low-stock alerts
* sold-quantity restock suggestions
* unallocated stock reminders

### Phase 2

Add richer recommendations such as:

* shelf-space reallocation ideas
* fast-moving vs slow-moving product analysis
* compartment utilization summaries

### Phase 3

Consider predictive features such as:

* demand forecasting
* store/category trends
* forward-looking stocking advice

## Documentation Intent

This file is a roadmap, not a statement of currently implemented code.
