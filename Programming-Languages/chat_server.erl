%% 
%%  Assignment: Programming Assignment 6 – Erlang Chat Server and Clients 
%%  Course: CS3363, Fall 2025
%%  Instructor: Richard Churchill
%%  Due: Saturday, November 15, 2025
%%  Submitted: 11/15 12:40 PM 
%%  Student: Kiaan Doolabh, kdoolab
%%

%%%-------------------------------------------------------------------
%%% chat_server.erl
%%% A simple chat server implemented using the gen_server behaviour.
%%% It maintains a list of connected client PIDs and supports broadcasting.
%%%-------------------------------------------------------------------

-module(chat_server).

-behaviour(gen_server).

%% Public API
-export([start_link/0, connect/2, disconnect/2, broadcast/3, stop/1]).

%% gen_server callbacks
-export([init/1, handle_call/3, handle_cast/2, handle_info/2, 
         terminate/2, code_change/3]).

%% Server state: a list of connected client PIDs
-record(state, {
    clients = []          %% List of connected clients
}).

%%--------------------------------------------------------------------
%% Starts the chat server as a locally registered gen_server process.
%%--------------------------------------------------------------------
start_link() ->
    gen_server:start_link({local, ?MODULE}, ?MODULE, [], []).

%%--------------------------------------------------------------------
%% Connects a client PID to the server.
%% The gen_server stores the PID in its client list.
%%--------------------------------------------------------------------
connect(Server, ClientPid) ->
    gen_server:call(Server, {connect, ClientPid}).

%%--------------------------------------------------------------------
%% Disconnects a client PID from the server.
%% Removes the PID from the client list.
%%--------------------------------------------------------------------
disconnect(Server, ClientPid) ->
    gen_server:call(Server, {disconnect, ClientPid}).

%%--------------------------------------------------------------------
%% Broadcasts a message from one client to all others.
%%--------------------------------------------------------------------
broadcast(Server, FromPid, Message) ->
    gen_server:cast(Server, {broadcast, FromPid, Message}).

%%--------------------------------------------------------------------
%% Stops the server gracefully.
%%--------------------------------------------------------------------
stop(Server) ->
    gen_server:call(Server, stop).

%%--------------------------------------------------------------------
%% Initializes server state with an empty client list.
%%--------------------------------------------------------------------
init([]) ->
    {ok, #state{clients = []}}.

%%--------------------------------------------------------------------
%% Handles synchronous requests (gen_server:call/2).
%%--------------------------------------------------------------------

%% Add the client if not already present
handle_call({connect, ClientPid}, _From, State=#state{clients = Clients}) ->
    NewState =
        case lists:member(ClientPid, Clients) of
            true -> State;  %% Already connected
            false -> State#state{clients = [ClientPid | Clients]}
        end,
    {reply, ok, NewState};

%% Remove client from list
handle_call({disconnect, ClientPid}, _From, State=#state{clients = Clients}) ->
    {reply, ok, State#state{clients = lists:delete(ClientPid, Clients)}};

%% Stop request
handle_call(stop, _From, State) ->
    {stop, normal, ok, State};

%% Unknown synchronous request
handle_call(_, _, State) ->
    {reply, {error, unknown_request}, State}.

%%--------------------------------------------------------------------
%% Handles asynchronous messages (gen_server:cast/2).
%%--------------------------------------------------------------------

%% Broadcast a message to all clients except the sender
handle_cast({broadcast, FromPid, Message}, State=#state{clients = Clients}) ->
    lists:foreach(
      fun(C) ->
          case C =/= FromPid of
              true ->
                  %% Forward the message to each client
                  gen_server:cast(C, {incoming_message, FromPid, Message});
              false ->
                  ok
          end
      end,
      Clients
    ),
    {noreply, State};

%% Ignore unknown cast messages
handle_cast(_, State) ->
    {noreply, State}.

%%--------------------------------------------------------------------
%% Handles generic messages not sent via call/cast.
%%--------------------------------------------------------------------
handle_info(_, State) ->
    {noreply, State}.

%%--------------------------------------------------------------------
%% Cleanup when server terminates.
%%--------------------------------------------------------------------
terminate(_, _) ->
    ok.

%%--------------------------------------------------------------------
%% Code upgrade handling (unused but required by behaviour).
%%--------------------------------------------------------------------
code_change(_, State, _) ->
    {ok, State}.
