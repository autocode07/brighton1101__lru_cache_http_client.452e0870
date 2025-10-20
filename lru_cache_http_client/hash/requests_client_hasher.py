from lru_cache_http_client.hash.hasher import Hasher
from collections.abc import Hashable


class RequestsClientHasher(Hasher):
    """
    Hashing class for making args passed to
    `lru_cache_http_client.http.requests_http_client.RequestsHttpClient`
    hashable.
    """

    def setup(self, *args, **kwargs):
        """
        Make args passed to `RequestsHttpClient.get` method hashable
        """
        hashable_args = []
    
        # Process positional arguments
        for arg in args:
            if self._is_hashable(arg):
                hashable_args.append(arg)
            elif isinstance(arg, dict):
                hashable_args.append(_RequestsArg_hashabledict(arg))
            else:
                # For other unhashable types, convert to string representation
                hashable_args.append(str(arg))
    
        # Process keyword arguments
        hashable_kwargs = {}
        for key, value in kwargs.items():
            if self._is_hashable(value):
                hashable_kwargs[key] = value
            elif isinstance(value, dict):
                hashable_kwargs[key] = _RequestsArg_hashabledict(value)
            else:
                # For other unhashable types, convert to string representation
                hashable_kwargs[key] = str(value)
    
        # Return a hashable tuple containing the processed arguments
        return (tuple(hashable_args), tuple(sorted(hashable_kwargs.items())))

    def _is_hashable(self, in_dict):
        return in_dict.__hash__ is not None


class _RequestsArg_hashabledict(dict):
    """
    Helper wrapper around dict class to make it hashable.
    Note that all items in dict must be of type str for this
    to work
    """

    def __init__(self, unhashable_dict=None):
        """
        Given a dict, or missing val, instantiate a dict
        that can be hashed. Useful for caching method above
        """
        if unhashable_dict is None:
            unhashable_dict = {}
        dict_items = unhashable_dict.items()
        for key, val in dict_items:
            if not isinstance(key, Hashable) or not isinstance(val, Hashable):
                raise TypeError("Unhashable params passed into function")
        super().__init__(dict_items)

    def __hash__(self):
        return hash(frozenset(sorted(self.items())))
