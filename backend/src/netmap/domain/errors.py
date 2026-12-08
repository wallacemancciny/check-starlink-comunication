class DomainError(Exception):
    """Erro base do domínio."""


class InvalidTopologyError(DomainError):
    """A topologia montada é inconsistente (nós duplicados, enlaces órfãos...)."""


class DataSourceUnavailableError(DomainError):
    """Uma fonte de dados (antena, roteador, probe) não respondeu."""
