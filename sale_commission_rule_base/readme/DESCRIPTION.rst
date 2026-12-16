Sale Commission Rule Base
=========================

This module extends the commission functionality to allow each commission rule
section (when using "By sections" commission type) to have its own calculation
base.

By default, the commission's base type (Sale/Invoice Amount or Margin) applies
to all sections. With this module, you can override the base type for individual
sections, enabling more flexible commission configurations.

Features
--------

* Adds an "Individual Base" field to commission sections
* Each section can independently use "Sale/Invoice Amount" or "Margin" as base
* If no individual base is set, the commission's base type is used (default behavior)