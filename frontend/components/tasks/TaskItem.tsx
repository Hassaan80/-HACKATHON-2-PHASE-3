'use client';

import { memo, useMemo } from 'react';
import { Task } from '@/lib/types';
import { Checkbox } from '@/components/ui/Checkbox';
import { Card, CardContent, CardFooter } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { formatDistanceToNow } from 'date-fns';
import { Edit, Trash2, CheckCircle, Clock } from 'lucide-react';
import { cn } from '@/lib/utils';

interface TaskItemProps {
  task: Task;
  onToggleComplete: (id: string, completed: boolean) => void;
  onEdit: (task: Task) => void;
  onDelete: (id: string) => void;
}

export const TaskItem = memo(({ task, onToggleComplete, onEdit, onDelete }: TaskItemProps) => {
  const createdAt = new Date(task.createdAt);
  const updatedAt = task.updatedAt ? new Date(task.updatedAt) : null;

  const timeAgo = useMemo(() => {
    if (task.completed && updatedAt) {
      return `Completed ${formatDistanceToNow(updatedAt, { addSuffix: true })}`;
    }
    return `Created ${formatDistanceToNow(createdAt, { addSuffix: true })}`;
  }, [task.completed, updatedAt, createdAt]);

  return (
    <Card
      className={cn(
        'group hover:shadow-md transition-all duration-200',
        task.completed && 'border-gray-200 bg-gray-50/50'
      )}
    >
      <CardContent className="p-4">
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-start gap-3 flex-1">
            <Checkbox
              checked={task.completed}
              onCheckedChange={(checked) => {
                onToggleComplete(task.id, checked as boolean);
              }}
              className="mt-1"
            />
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <h3
                  className={cn(
                    'text-lg font-medium leading-tight',
                    task.completed && 'line-through text-gray-500'
                  )}
                >
                  {task.title}
                </h3>
              </div>

              {task.description && (
                <p className={cn(
                  'mt-1 text-gray-600 text-sm',
                  task.completed && 'line-through text-gray-400'
                )}>
                  {task.description}
                </p>
              )}

              <div className="flex items-center gap-3 mt-3 text-xs text-gray-500">
                <div className="flex items-center gap-1">
                  <Clock className="h-3 w-3" />
                  <span>{timeAgo}</span>
                </div>

                {task.completed && (
                  <div className="flex items-center gap-1 text-green-600">
                    <CheckCircle className="h-3 w-3" />
                    <span>Completed</span>
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => onEdit(task)}
              className="h-8 w-8 p-0"
              title="Edit task"
            >
              <Edit className="h-4 w-4" />
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => onDelete(task.id)}
              className="h-8 w-8 p-0 text-red-600 hover:text-red-700 hover:bg-red-50"
              title="Delete task"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
});

TaskItem.displayName = 'TaskItem';
