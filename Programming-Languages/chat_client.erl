%% 
%%  Assignment: Programming Assignment 6 – Erlang Chat Server and Clients 
%%  Course: CS3363, Fall 2025
%%  Instructor: Richard Churchill
%%  Due: Saturday, November 15, 2025
%%  Submitted: 11/15 12:40 PM 
%%  Student: Kiaan Doolabh, kdoolab
%%

%%%-------------------------------------------------------------------
%%% chat_client.erl
%%% A gen_server-based chat client that can connect to a chat server,
%%% send messages, and receive broadcasted messages.
%%%-------------------------------------------------------------------

-module(chat_client).

-behaviour(gen_server).

%% Public API
-export([start_link/0, connect/2, send_message/2, stop/1]).

%% gen_server callback functions
-export([init/1, handle_call/3, handle_cast/2, handle_info/2,
         terminate/2, code_change/3]).

%% Client state contains only the server PID once connected
-record(state, {
    server = undefined      %% Set to server PID after connection
}).

%%--------------------------------------------------------------------
%% Starts the client process (not registered, anonymous gen_server).
%%--------------------------------------------------------------------
start_link() ->
    gen_server:start_link(?MODULE, [], []).

%%--------------------------------------------------------------------
%% Connects this client process (ClientPid) to the server process (ServerPid).
%% Calls are synchronous, using gen_server:call/2.
%%--------------------------------------------------------------------
connect(ClientPid, ServerPid) ->
    gen_server:call(ClientPid, {connect, ServerPid}).

%%--------------------------------------------------------------------
%% Sends a message from this client to the chat server for broadcasting.
%%--------------------------------------------------------------------
send_message(ClientPid, Message) ->
    gen_server:call(ClientPid, {send_message, Message}).

%%--------------------------------------------------------------------
%% Stops the client and disconnects it from the server if connected.
%%--------------------------------------------------------------------
stop(ClientPid) ->
    gen_server:call(ClientPid, stop).

%%--------------------------------------------------------------------
%% Initializes the client with no server connected.
%%--------------------------------------------------------------------
init([]) ->
    {ok, #state{server = undefined}}.

%%--------------------------------------------------------------------
%% Handles synchronous requests (gen_server:call/2).
%%--------------------------------------------------------------------

%% Connect this client to the server
handle_call({connect, ServerPid}, _From, State) ->
    %% Notify the server that this client is now connected
    chat_server:connect(ServerPid, self()),
    {reply, ok, State#state{server = ServerPid}};

%% Attempting to send a message before connecting
handle_call({send_message, _Message}, _From, State=#state{server = undefined}) ->
    {reply, {error, not_connected}, State};

%% Send a message to the server for broadcasting
handle_call({send_message, Message}, _From, State=#state{server = Server}) ->
    chat_server:broadcast(Server, self(), Message),
    {reply, ok, State};

%% Stop client and disconnect from server if needed
handle_call(stop, _From, State=#state{server = Server}) ->
    case Server of
        undefined -> ok;
        _ -> chat_server:disconnect(Server, self())
    end,
    {stop, normal, ok, State};

%% Catch-all for unknown messages
handle_call(_, _, State) ->
    {reply, {error, unknown_request}, State}.

%%--------------------------------------------------------------------
%% Handles asynchronous messages (gen_server:cast/2).
%%--------------------------------------------------------------------

%% Incoming broadcast from server
handle_cast({incoming_message, FromPid, Message}, State) ->
    io:format("~p received message from ~p: ~p~n",
              [self(), FromPid, Message]),
    {noreply, State};

%% Ignore any other cast messages
handle_cast(_, State) ->
    {noreply, State}.

%%--------------------------------------------------------------------
%% Handles unexpected messages not sent via call/cast.
%%--------------------------------------------------------------------
handle_info(_, State) ->
    {noreply, State}.

%%--------------------------------------------------------------------
%% Cleanup when the client shuts down.
%%--------------------------------------------------------------------
terminate(_, _) ->
    ok.

%%--------------------------------------------------------------------
%% Code upgrade handler (unused but required by gen_server).
%%--------------------------------------------------------------------
code_change(_, State, _) ->
    {ok, State}.
