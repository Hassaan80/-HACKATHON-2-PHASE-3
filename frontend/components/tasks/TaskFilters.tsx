'use client';

import React from 'react';
import { Checkbox } from '@/components/ui/Checkbox';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { X } from 'lucide-react';

type FilterType = 'all' | 'active' | 'completed';

interface TaskFiltersProps {
  filter: FilterType;
  onFilterChange: (filter: FilterType) => void;
  searchQuery: string;
  onSearchChange: (query: string) => void;
  priorityFilter: string[];
  onPriorityFilterChange: (priorities: string[]) => void;
  tagFilter: string[];
  onTagFilterChange: (tags: string[]) => void;
  availablePriorities: string[];
  availableTags: string[];
}

export function TaskFilters({
  filter,
  onFilterChange,
  searchQuery,
  onSearchChange,
  priorityFilter,
  onPriorityFilterChange,
  tagFilter,
  onTagFilterChange,
  availablePriorities,
  availableTags,
}: TaskFiltersProps) {
  const handlePriorityChange = (priority: string, checked: boolean) => {
    if (checked) {
      const newFilter = [...priorityFilter, priority].filter((item, index, self) => self.indexOf(item) === index);
      onPriorityFilterChange(newFilter);
    } else {
      onPriorityFilterChange(priorityFilter.filter((p) => p !== priority));
    }
  };

  const handleTagChange = (tag: string, checked: boolean) => {
    if (checked) {
      const newFilter = [...tagFilter, tag].filter((item, index, self) => self.indexOf(item) === index);
      onTagFilterChange(newFilter);
    } else {
      onTagFilterChange(tagFilter.filter((t) => t !== tag));
    }
  };

  const clearPriority = (priority: string) => {
    onPriorityFilterChange(priorityFilter.filter((p) => p !== priority));
  };

  const clearTag = (tag: string) => {
    onTagFilterChange(tagFilter.filter((t) => t !== tag));
  };

  const clearAllFilters = () => {
    onFilterChange('all');
    onSearchChange('');
    onPriorityFilterChange([]);
    onTagFilterChange([]);
  };

  const hasActiveFilters = searchQuery || priorityFilter.length > 0 || tagFilter.length > 0 || filter !== 'all';

  return (
    <div className="space-y-4">
      {/* Search */}
      <Input
        placeholder="Search tasks..."
        value={searchQuery}
        onChange={(e) => onSearchChange(e.target.value)}
        className="w-full"
      />

      {/* Status Filter */}
      <div className="flex gap-2 flex-wrap">
        {(['all', 'active', 'completed'] as FilterType[]).map((f) => (
          <Button
            key={f}
            variant={filter === f ? 'default' : 'outline'}
            size="sm"
            onClick={() => onFilterChange(f)}
          >
            {f === 'all' ? 'All' : f.charAt(0).toUpperCase() + f.slice(1)}
          </Button>
        ))}
      </div>

      {/* Priority Filter */}
      {availablePriorities.length > 0 && (
        <div className="space-y-2">
          <label className="text-sm font-medium text-gray-900">Priority</label>
          <div className="flex flex-wrap gap-3">
            {availablePriorities.map((p) => (
              <div key={p} className="flex items-center space-x-2">
                <Checkbox
                  id={`priority-${p}`}
                  checked={priorityFilter.includes(p)}
                  onCheckedChange={(checked) => handlePriorityChange(p, checked as boolean)}
                />
                <label htmlFor={`priority-${p}`} className="text-sm text-gray-700 cursor-pointer select-none">
                  {p}
                </label>
              </div>
            ))}
          </div>
          {priorityFilter.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {priorityFilter.map((p) => (
                <Badge key={p} variant="secondary" className="flex items-center gap-1">
                  {p}
                  <Button
                    variant="ghost"
                    size="sm"
                    className="h-4 w-4 p-0 -ml-1"
                    onClick={() => clearPriority(p)}
                  >
                    <X className="h-3 w-3" />
                  </Button>
                </Badge>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tag Filter */}
      {availableTags.length > 0 && (
        <div className="space-y-2">
          <label className="text-sm font-medium text-gray-900">Tags</label>
          <div className="flex flex-wrap gap-3 max-h-24 overflow-y-auto p-1 border rounded-md">
            {availableTags.map((t) => (
              <div key={t} className="flex items-center space-x-2">
                <Checkbox
                  id={`tag-${t}`}
                  checked={tagFilter.includes(t)}
                  onCheckedChange={(checked) => handleTagChange(t, checked as boolean)}
                />
                <label htmlFor={`tag-${t}`} className="text-sm text-gray-700 cursor-pointer select-none">
                  {t}
                </label>
              </div>
            ))}
          </div>
          {tagFilter.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {tagFilter.map((t) => (
                <Badge key={t} variant="secondary" className="flex items-center gap-1">
                  {t}
                  <Button
                    variant="ghost"
                    size="sm"
                    className="h-4 w-4 p-0 -ml-1"
                    onClick={() => clearTag(t)}
                  >
                    <X className="h-3 w-3" />
                  </Button>
                </Badge>
              ))}
            </div>
          )}
        </div>
      )}

      {hasActiveFilters && (
        <Button variant="outline" size="sm" onClick={clearAllFilters} className="w-full">
          Clear Filters
        </Button>
      )}
    </div>
  );
}