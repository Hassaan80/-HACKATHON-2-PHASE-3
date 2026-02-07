'use client';

import { ToolCall } from '@/lib/types';
import { CheckCircle, XCircle, Wrench } from 'lucide-react';
import { clsx } from 'clsx';

interface ToolCallDisplayProps {
  toolCall: ToolCall;
}

// Tool display names
const TOOL_NAMES: Record<string, string> = {
  create_task: 'Create Task',
  list_tasks: 'List Tasks',
  update_task: 'Update Task',
  complete_task: 'Complete Task',
  delete_task: 'Delete Task',
};

export function ToolCallDisplay({ toolCall }: ToolCallDisplayProps) {
  const success = toolCall.outputs?.success === true;
  const toolName = TOOL_NAMES[toolCall.tool] || toolCall.tool;
  const message = toolCall.outputs?.message as string | undefined;

  return (
    <div
      className={clsx(
        'flex items-start gap-2 p-2 rounded-md text-sm',
        success
          ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800'
          : 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800'
      )}
    >
      {/* Icon */}
      <div className="flex-shrink-0 mt-0.5">
        {success ? (
          <CheckCircle className="w-4 h-4 text-green-600 dark:text-green-400" />
        ) : (
          <XCircle className="w-4 h-4 text-red-600 dark:text-red-400" />
        )}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-1.5">
          <Wrench className="w-3 h-3 text-gray-500" />
          <span className="font-medium text-gray-700 dark:text-gray-300">
            {toolName}
          </span>
        </div>

        {message && (
          <p
            className={clsx(
              'mt-0.5',
              success
                ? 'text-green-700 dark:text-green-300'
                : 'text-red-700 dark:text-red-300'
            )}
          >
            {message}
          </p>
        )}

        {/* Show task details for create_task */}
        {toolCall.tool === 'create_task' && toolCall.outputs?.title && (
          <p className="mt-0.5 text-gray-600 dark:text-gray-400">
            Task: {toolCall.outputs.title as string}
          </p>
        )}
      </div>
    </div>
  );
}
