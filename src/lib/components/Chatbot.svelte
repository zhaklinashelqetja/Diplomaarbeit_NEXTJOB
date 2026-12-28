<script>
    import { localizedUrl } from '$lib/api.js';
    import { isLoggedIn, currentUser } from '$lib/auth.js';
    import * as m from '$lib/paraglide/messages.js';
    import { tick, untrack } from 'svelte';

    let open = $state(false);
    let message = $state('');
    let messages = $state([]);
    let loading = $state(false);
    let error = $state('');
    let conversationId = $state(null);
    let messageContainer = $state();
    let generation = 0;



    function newChat() {
        generation++;
        messages = [];
        conversationId = null;
        message = '';
        error = '';
        loading = false;
    }

    $effect(() => {
        const userId = $currentUser?.user_id;
        const loggedIn = $isLoggedIn;

        untrack(() => {
            newChat();
            open = false;
        });
    });

    async function scrollToBottom() {
        await tick();

        if (messageContainer) {
            messageContainer.scrollTop =
                messageContainer.scrollHeight;
        }
    }

    async function toggleChat() {
        open = !open;

        if (open) {
            await scrollToBottom();
        }
    }

    async function sendMessage() {
        const question = message.trim();

        if (!question || loading || question.length > 500) return;

        const token = localStorage.getItem('token');
        if (!token) return;

        const requestGeneration = generation;

        messages = [
            ...messages,
            { role: 'user', content: question }
        ];

        message = '';
        loading = true;
        error = '';

        scrollToBottom();

        try {
            const response = await fetch(
                localizedUrl('/api/chat'),
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        Authorization: `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        message: question,
                        conversation_id: conversationId
                    })
                }
            );

            const data = await response.json();

            if (requestGeneration !== generation) return;

            if (!response.ok || typeof data.reply !== 'string') {
                throw new Error('Chat request failed');
            }

            conversationId = data.conversation_id;

            messages = [
                ...messages,
                { role: 'assistant', content: data.reply }
            ];
        } catch (err) {
            if (requestGeneration === generation) {
                error = m.chatbot_error();
                console.error('Chatbot:', err);
            }
        } finally {
            if (requestGeneration === generation) {
                loading = false;
                scrollToBottom();
            }
        }
    }
</script>

{#if $isLoggedIn && $currentUser}
    {#if open}
        <section
            aria-label={m.chatbot_assistant_label()}
            class="fixed bottom-24 right-4 z-[1000]
                   flex h-[520px] max-h-[70dvh]
                   w-[calc(100vw-2rem)] max-w-[380px]
                   flex-col overflow-hidden rounded-2xl
                   border border-[#A8B79E]
                   bg-[#F5F1EE] shadow-xl sm:right-6"
        >
            <header
                class="flex items-center gap-3
                       bg-[#2A2E38] p-4 text-white"
            >
                <div
                    class="flex h-10 w-10 items-center
                           justify-center rounded-full bg-[#62AA97]"
                >
                    <svg
                        width="22"
                        height="22"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="1.7"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                    >
                        <rect x="3" y="7" width="18" height="14" rx="4"/>
                        <path d="M12 3v4M8 12h.01M16 12h.01M8 17h8"/>
                    </svg>
                </div>

                <div class="flex-1">
                    <p class="font-semibold">NextJob Assistant</p>
                    <p class="text-xs text-[#A8B79E]">
                        {m.chatbot_subtitle()}
                    </p>
                </div>

                <button
                    type="button"
                    onclick={newChat}
                    title={m.chatbot_new_chat()}
                    aria-label={m.chatbot_new_chat()}
                    class="p-2 text-xl hover:text-[#62AA97]"
                >
                    +
                </button>

                <button
                    type="button"
                    onclick={() => open = false}
                    aria-label={m.chatbot_close()}
                    class="p-2 text-xl hover:text-[#62AA97]"
                >
                    ×
                </button>
            </header>

            <div
                bind:this={messageContainer}
                aria-live="polite"
                class="flex flex-1 flex-col gap-3
                       overflow-y-auto p-4"
            >
                <div
                    class="max-w-[85%] self-start rounded-xl
                           bg-white p-3 text-sm text-[#2A2E38]"
                >
                    {m.chatbot_welcome()}
                </div>

                {#each messages as item}
                    <div
                        class="max-w-[85%] whitespace-pre-wrap
                               break-words rounded-xl p-3 text-sm
                               {item.role === 'user'
                                   ? 'self-end bg-[#A8B79E] text-[#2A2E38]'
                                   : 'self-start bg-white text-[#2A2E38]'}"
                    >
                        {item.content}
                    </div>
                {/each}

                {#if loading}
                    <p class="animate-pulse text-xs text-[#2A2E38]/60">
                        {m.chatbot_loading()}
                    </p>
                {/if}

                {#if error}
                    <p class="text-sm text-red-600">
                        {error}
                    </p>
                {/if}
            </div>

            <form
                onsubmit={(event) => {
                    event.preventDefault();
                    sendMessage();
                }}
                class="border-t border-[#A8B79E]/40 p-3"
            >
                <div
                    class="flex items-center gap-2 rounded-xl
                           border border-[#A8B79E] bg-white p-2"
                >
                    <input
                        bind:value={message}
                        maxlength="500"
                        placeholder={m.chatbot_placeholder()}
                        aria-label={m.chatbot_placeholder()}
                        class="min-w-0 flex-1 bg-transparent
                               px-2 text-sm text-[#2A2E38] outline-none"
                    />

                    <button
                        type="submit"
                        disabled={loading || !message.trim()}
                        aria-label={m.chatbot_send()}
                        class="rounded-lg bg-[#62AA97] p-3
                               text-white disabled:opacity-40"
                    >
                        <svg
                            width="18"
                            height="18"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            stroke-width="2"
                            stroke-linecap="round"
                            stroke-linejoin="round"
                        >
                            <path d="m22 2-7 20-4-9-9-4 20-7Z"/>
                            <path d="M22 2 11 13"/>
                        </svg>
                    </button>
                </div>

                <p class="mt-2 text-center text-[10px] text-[#2A2E38]/60">
                    {m.chatbot_disclaimer()}
                </p>
            </form>
        </section>
    {/if}

    <button
        type="button"
        onclick={toggleChat}
        aria-label={m.chatbot_assistant_label()}
        aria-expanded={open}
        class="fixed bottom-6 right-4 z-[1000]
               flex h-14 w-14 items-center justify-center
               rounded-full bg-[#2A2E38] text-white
               shadow-lg transition hover:bg-[#62AA97]
               sm:right-6"
    >
        {#if open}
            <span class="text-3xl">×</span>
        {:else}
            <svg
                width="28"
                height="28"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.7"
                stroke-linecap="round"
                stroke-linejoin="round"
            >
                <rect x="3" y="7" width="18" height="14" rx="4"/>
                <path d="M12 3v4M8 12h.01M16 12h.01M8 17h8"/>
            </svg>
        {/if}
    </button>
{/if}
