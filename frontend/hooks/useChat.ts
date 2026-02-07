'use client';

import { useState, useCallback } from 'react';
import { ChatMessage, Conversation, ToolCall } from '@/lib/types';
import { chatApi } from '@/lib/api';

interface UseChatOptions {
  conversationId?: string;
  onError?: (error: Error) => void;
}

interface UseChatReturn {
  messages: ChatMessage[];
  conversations: Conversation[];
  currentConversationId: string | undefined;
  isLoading: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
  loadConversation: (id: string) => Promise<void>;
  loadConversations: () => Promise<void>;
  startNewConversation: () => void;
  deleteConversation: (id: string) => Promise<void>;
}

export function useChat(options: UseChatOptions = {}): UseChatReturn {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | undefined>(
    options.conversationId
  );
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load all conversations
  const loadConversations = useCallback(async () => {
    try {
      const response = await chatApi.getConversations();
      setConversations(response.conversations);
    } catch (err) {
      console.error('Failed to load conversations:', err);
      options.onError?.(err as Error);
    }
  }, [options]);

  // Load a specific conversation
  const loadConversation = useCallback(async (id: string) => {
    try {
      setIsLoading(true);
      setError(null);
      const response = await chatApi.getConversation(id);
      setMessages(response.messages);
      setCurrentConversationId(id);
    } catch (err) {
      console.error('Failed to load conversation:', err);
      setError('Failed to load conversation');
      options.onError?.(err as Error);
    } finally {
      setIsLoading(false);
    }
  }, [options]);

  // Start a new conversation
  const startNewConversation = useCallback(() => {
    setMessages([]);
    setCurrentConversationId(undefined);
    setError(null);
  }, []);

  // Delete a conversation
  const deleteConversation = useCallback(async (id: string) => {
    try {
      await chatApi.deleteConversation(id);
      setConversations((prev) => prev.filter((c) => c.id !== id));

      if (id === currentConversationId) {
        startNewConversation();
      }
    } catch (err) {
      console.error('Failed to delete conversation:', err);
      setError('Failed to delete conversation');
      options.onError?.(err as Error);
    }
  }, [currentConversationId, startNewConversation, options]);

  // Send a message
  const sendMessage = useCallback(async (content: string) => {
    // Optimistic update: add user message immediately
    const tempUserMessage: ChatMessage = {
      id: `temp-user-${Date.now()}`,
      role: 'user',
      content,
      createdAt: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, tempUserMessage]);
    setIsLoading(true);
    setError(null);

    try {
      const response = await chatApi.sendMessage({
        message: content,
        conversationId: currentConversationId,
      });

      // Update conversation ID if this was a new conversation
      if (!currentConversationId) {
        setCurrentConversationId(response.conversationId);
        // Refresh conversation list
        loadConversations();
      }

      // Add assistant response
      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.response,
        toolCalls: response.toolCalls,
        createdAt: response.createdAt,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      console.error('Failed to send message:', err);
      setError(err?.error?.message || 'Failed to send message');

      // Remove optimistic message on error
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMessage.id));

      options.onError?.(err as Error);
    } finally {
      setIsLoading(false);
    }
  }, [currentConversationId, loadConversations, options]);

  return {
    messages,
    conversations,
    currentConversationId,
    isLoading,
    error,
    sendMessage,
    loadConversation,
    loadConversations,
    startNewConversation,
    deleteConversation,
  };
}
