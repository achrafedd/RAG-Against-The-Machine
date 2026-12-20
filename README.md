*This project has been created as part of the 42 curriculum by aeddiba.*

# RAG Against The Machine


### Description
___
This project implements a Retrieval-Augmented Generation (RAG) pipeline for answering questions about a large codebase. The system ingests a repository, indexes it into searchable chunks, retrieves the most relevant snippets for a question, and uses a local language model to answer in a grounded way.

The target corpus for this project is the vLLM repository shipped with the assignment. The goal is to locate the relevant source files and character ranges, rank them by relevance, and generate answers that stay grounded in the retrieved evidence instead of relying on model memory alone.

The system is built to satisfy the assignment requirements described in the project PDF and follows the expected CLI workflow used during evaluation.
