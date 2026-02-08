'use client';

import { Conversation } from '@/lib/types';
import { MessageSquare, Plus, Trash2 } from 'lucide-react';
import { format } from 'date-fns';
import { clsx } from 'clsx';

interface ConversationHistoryProps {
  conversations: Conversation[];
  currentConversationId?: string;
  onSelectConversation: (id: string) => void;
  onNewConversation: () => void;
  onDeleteConversation: (id: string) => void;
  isLoading?: boolean;
}

export function ConversationHistory({
  conversations,
  currentConversationId,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
  isLoading = false,
}: ConversationHistoryProps) {
  return (
    <div className="flex flex-col h-full bg-gray-50 dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h2 className="font-semibold text-gray-900 dark:text-white">Chats</h2>
        <button
          onClick={onNewConversation}
          className="p-2 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
          aria-label="New conversation"
        >
          <Plus className="w-5 h-5 text-gray-600 dark:text-gray-300" />
        </button>
      </div>

      {/* Conversation list */}
      <div className="flex-1 overflow-y-auto">
        {isLoading ? (
          <div className="p-4 text-center text-gray-500">Loading...</div>
        ) : conversations.length === 0 ? (
          <div className="p-4 text-center text-gray-500 dark:text-gray-400">
            No conversations yet
          </div>
        ) : (
          <ul className="p-2 space-y-1">
            {conversations.map((conversation) => (
              <li key={conversation.id}>
                {/* Wrapper is now a div, NOT a button */}
                <div
                  onClick={() => onSelectConversation(conversation.id)}
                  className={clsx(
                    'w-full flex items-start gap-3 p-3 rounded-lg transition-colors group cursor-pointer',
                    currentConversationId === conversation.id
                      ? 'bg-blue-100 dark:bg-blue-900/30'
                      : 'hover:bg-gray-100 dark:hover:bg-gray-700'
                  )}
                >
                  <MessageSquare
                    className={clsx(
                      'w-5 h-5 flex-shrink-0 mt-0.5',
                      currentConversationId === conversation.id
                        ? 'text-blue-600 dark:text-blue-400'
                        : 'text-gray-400'
                    )}
                  />

                  <div className="flex-1 min-w-0">
                    <p
                      className={clsx(
                        'font-medium truncate',
                        currentConversationId === conversation.id
                          ? 'text-blue-900 dark:text-blue-100'
                          : 'text-gray-900 dark:text-gray-100'
                      )}
                    >
                      {conversation.title || 'New conversation'}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">
                      {format(
                        new Date(conversation.updatedAt),
                        'MMM d, h:mm a'
                      )}
                    </p>
                  </div>

                  {/* Delete button (now valid HTML) */}
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteConversation(conversation.id);
                    }}
                    className="p-1.5 rounded opacity-0 group-hover:opacity-100 hover:bg-red-100 dark:hover:bg-red-900/30 transition-all"
                    aria-label="Delete conversation"
                  >
                    <Trash2 className="w-4 h-4 text-red-500" />
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
