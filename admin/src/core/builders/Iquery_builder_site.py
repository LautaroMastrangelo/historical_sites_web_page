from abc import ABC, abstractmethod

class IQueryBuilderSite(ABC):

    @abstractmethod
    def filter_by_search(self, search): pass
    
    @abstractmethod
    def filter_by_name(self, name): pass

    @abstractmethod
    def filter_by_description(self, description): pass

    @abstractmethod
    def filter_by_city(self, city): pass

    @abstractmethod
    def filter_by_province(self, province): pass

    @abstractmethod
    def filter_by_state_of_conservation(self, state_of_conservation): pass

    @abstractmethod
    def filter_by_date_range(self, start, end): pass

    @abstractmethod
    def filter_by_tags_ids(self, tags_ids): pass

    @abstractmethod
    def filter_by_tags(self, tags): pass

    @abstractmethod
    def filter_by_visibility(self, visibility): pass

    @abstractmethod
    def get_result(self): pass

    @abstractmethod
    def order_by(self, field, descending=True): pass