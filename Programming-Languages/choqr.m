function [X, XminusM, XminusN, C, L] = choqr(X, m)
%==========================================================================
% Assignment: Programming Assignment 4 – MATLAB Slices
%
% Course:     CS3363, Fall 2025
% Instructor: Richard Churchill
% Due:        October 18, 2025 @ 11:59 PM
% Submitted:  10/18/25 1:05 PM
% Student:    Kiaan Doolabh, kdoolab
%
%==========================================================================
% Function Name:
%   choqr
%
% Description:
%   Performs Cholesky and QR decompositions on a given positive definite
%   matrix and returns reconstructed matrices for numerical comparison.
%
%   The function:
%       • Validates input matrix X and integer m
%       • Computes the Cholesky decomposition (C)
%       • Computes the QR decomposition (Q, R)
%       • Constructs M = C' * C and N = Q * R
%       • Computes the Cholesky decomposition (L) of the top-left m×m slice
%         of M
%       • Returns X, (X - M), (X - N), C, and L
%
%   Observations:
%       * MATLAB’s chol returns an upper-triangular C such that X = C' * C.
%       * The top-left m×m block of C closely matches L, the Cholesky factor
%         of the leading principal submatrix of M.
%       * The matrices X - M and X - N should be nearly zero, with small
%         numerical differences due to finite-precision arithmetic.
%
% Inputs:
%   X : n×n positive definite matrix (n even, n ≥ 12)
%   m : integer between 3 and 6 (inclusive)
%
% Outputs:
%   X         - original input matrix (or 0 if invalid)
%   XminusM   - X - M, where M = C' * C (or 0 if invalid)
%   XminusN   - X - N, where N = Q * R (or 0 if invalid)
%   C         - Cholesky factor (upper triangular)
%   L         - Cholesky factor of top-left m×m block of M
%
%==========================================================================

    %----------------------%
    %  Input Verification  %
    %----------------------%
    [nRows, nCols] = size(X);
    valid = true;

    if nRows ~= nCols
        valid = false;
    end

    n = nRows;
    if valid
        if (mod(n,2) ~= 0) || (n < 12) || (n ~= floor(n))
            valid = false;
        end
    end

    if ~(isscalar(m) && m == floor(m) && (m >= 3) && (m <= 6))
        valid = false;
    end

    % If invalid inputs, return zeros
    if ~valid
        X = 0;
        XminusM = 0;
        XminusN = 0;
        C = 0;
        L = 0;
        return;
    end

    %---------------------------%
    %  Cholesky and QR Decomp   %
    %---------------------------%
    try
        C = chol(X);     % MATLAB chol returns upper-triangular C s.t. X = C' * C
    catch
        % If X not positive definite
        X = 0;
        XminusM = 0;
        XminusN = 0;
        C = 0;
        L = 0;
        return;
    end

    [Q, R] = qr(X);      % QR decomposition

    %---------------------------%
    %  Matrix Reconstructions   %
    %---------------------------%
    M = C' * C;          % Reconstruct using Cholesky
    N = Q * R;           % Reconstruct using QR

    %---------------------------%
    %  m×m Cholesky Submatrix   %
    %---------------------------%
    L = chol(M(1:m, 1:m));  % Upper-triangular factor

    %---------------------------%
    %  Return Final Results     %
    %---------------------------%
    XminusM = X - M;
    XminusN = X - N;
end
