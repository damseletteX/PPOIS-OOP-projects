"""Custom exceptions for the generic undirected graph container."""


class GraphError(Exception):
    """Base exception for all undirected graph errors."""


class VertexNotFoundError(GraphError):
    """Raised when a referenced vertex does not exist in the graph."""


class DuplicateVertexError(GraphError):
    """Raised when attempting to add a vertex that already exists."""


class EdgeNotFoundError(GraphError):
    """Raised when a referenced edge does not exist in the graph."""


class DuplicateEdgeError(GraphError):
    """Raised when attempting to add an edge that already exists."""


class SelfLoopError(GraphError):
    """Raised when attempting to create a self-loop in a simple undirected graph."""


class GraphIteratorError(GraphError):
    """Raised on invalid graph iterator state or concurrent external modification."""


class ReadOnlyIteratorError(GraphIteratorError):
    """Raised when attempting to mutate the graph through a const (read-only) iterator."""
