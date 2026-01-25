%% 
%%  Assignment: Programming Assignment 6 – Erlang Chat Server and Clients 
%%  Course: CS3363, Fall 2025
%%  Instructor: Richard Churchill
%%  Due: Saturday, November 15, 2025
%%  Submitted: 11/15 12:40 PM 
%%  Student: Kiaan Doolabh, kdoolab
%%

%%%-------------------------------------------------------------------
%%% chat_script.erl
%%% This script starts the chat server and three chat clients.
%%% It then connects each client to the server and sends sample messages.
%%%
%%% You can run this script in the Erlang shell to verify that the
%%% server and clients work correctly.
%%%-------------------------------------------------------------------

-module(chat_script).

%% Public entry point
-export([start/0]).

%%--------------------------------------------------------------------
%% start/0
%% This function:
%%  1. Starts the chat server
%%  2. Starts three chat clients
%%  3. Connects all clients to the server
%%  4. Sends test messages from each client
%%  5. Returns a tuple containing the server PID and the list of clients
%%
%% Run this in the Erlang shell with:
%%     c(chat_server), c(chat_client), c(chat_script).
%%     chat_script:start().
%%--------------------------------------------------------------------
start() ->
    %% Start the chat server
    {ok, Server} = chat_server:start_link(),
    io:format("Server started at ~p~n", [Server]),

    %% Start three separate clients
    {ok, C1} = chat_client:start_link(),
    {ok, C2} = chat_client:start_link(),
    {ok, C3} = chat_client:start_link(),

    %% Connect each client to the server
    chat_client:connect(C1, Server),
    chat_client:connect(C2, Server),
    chat_client:connect(C3, Server),

    %% Each client sends a message; the others will receive it
    chat_client:send_message(C1, "Hello from client 1!"),
    chat_client:send_message(C2, "Hello from client 2!"),
    chat_client:send_message(C3, "Hello from client 3!"),

    %% Return server and client PIDs for reference
    {Server, [C1, C2, C3]}.
